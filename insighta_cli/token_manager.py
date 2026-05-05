"""Token management and refresh logic."""

import time
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import requests
from .config import Credentials, BACKEND_URL


class TokenManager:
    """Manages OAuth tokens and their lifecycle."""

    @staticmethod
    def is_token_expired(token_data: Dict[str, Any]) -> bool:
        """Check if access token is expired."""
        if "expires_at" not in token_data:
            return True

        expires_at = token_data["expires_at"]
        # Refresh if within 30 seconds of expiry
        return time.time() >= (expires_at - 30)

    @staticmethod
    def refresh_access_token() -> Tuple[bool, Optional[str], Optional[str]]:
        """Attempt to refresh the access token using the refresh token."""
        creds = Credentials.load()
        if not creds or not creds.get("refresh_token"):
            return False, None, None

        try:
            response = requests.post(
                f"{BACKEND_URL}/auth/refresh",
                json={"refresh_token": creds["refresh_token"]},
                timeout=10,
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    new_access_token = data.get("access_token")
                    new_refresh_token = data.get("refresh_token")

                    # Update stored credentials
                    creds["access_token"] = new_access_token
                    creds["refresh_token"] = new_refresh_token
                    creds["expires_at"] = time.time() + 180  # 3 minutes

                    Credentials.save(creds)
                    return True, new_access_token, new_refresh_token

        except requests.RequestException:
            pass

        return False, None, None

    @staticmethod
    def get_valid_token() -> Optional[str]:
        """Get a valid access token, refreshing if necessary."""
        creds = Credentials.load()
        if not creds:
            return None

        access_token = creds.get("access_token")

        # Check if token is expired
        if TokenManager.is_token_expired(creds):
            success, new_token, _ = TokenManager.refresh_access_token()
            if success:
                return new_token
            # Refresh failed - token is not valid
            return None

        return access_token

    @staticmethod
    def save_tokens(access_token: str, refresh_token: str, user_info: Dict[str, Any]) -> None:
        """Save new tokens and user information."""
        credentials_data = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user_info": user_info,
            "expires_at": time.time() + 180,  # 3 minutes
            "issued_at": time.time(),
        }
        Credentials.save(credentials_data)
