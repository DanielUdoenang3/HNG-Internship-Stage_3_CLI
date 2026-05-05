"""Configuration management for Insighta CLI."""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Directories
INSIGHTA_HOME = Path.home() / ".insighta"
CREDENTIALS_FILE = INSIGHTA_HOME / "credentials.json"

# Ensure directory exists
INSIGHTA_HOME.mkdir(exist_ok=True)

# API Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
BACKEND_PROD_URL = os.getenv("BACKEND_PROD_URL", "https://api.insightlabs.io")

# OAuth Configuration
GITHUB_OAUTH_AUTHORIZE = "https://github.com/login/oauth/authorize"
GITHUB_OAUTH_ACCESS_TOKEN = "https://github.com/login/oauth/access_token"

# CLI Configuration
CLI_CALLBACK_HOST = os.getenv("CLI_CALLBACK_HOST", "127.0.0.1")
CLI_CALLBACK_PORT = int(os.getenv("CLI_CALLBACK_PORT", "8888"))

# OAuth PKCE
OAUTH_SCOPES = "user:email"


class Credentials:
    """Manages user credentials and tokens locally."""

    @staticmethod
    def save(credentials_data: Dict[str, Any]) -> None:
        """Save credentials to local storage."""
        try:
            with open(CREDENTIALS_FILE, "w") as f:
                json.dump(credentials_data, f, indent=2)
            # Set secure permissions (0o600 = read/write for owner only)
            os.chmod(CREDENTIALS_FILE, 0o600)
        except Exception as e:
            raise RuntimeError(f"Failed to save credentials: {str(e)}")

    @staticmethod
    def load() -> Optional[Dict[str, Any]]:
        """Load credentials from local storage."""
        try:
            if CREDENTIALS_FILE.exists():
                with open(CREDENTIALS_FILE, "r") as f:
                    return json.load(f)
        except Exception:
            pass
        return None

    @staticmethod
    def clear() -> None:
        """Clear stored credentials."""
        try:
            if CREDENTIALS_FILE.exists():
                CREDENTIALS_FILE.unlink()
        except Exception as e:
            raise RuntimeError(f"Failed to clear credentials: {str(e)}")

    @staticmethod
    def get_access_token() -> Optional[str]:
        """Get the current access token."""
        creds = Credentials.load()
        return creds.get("access_token") if creds else None

    @staticmethod
    def get_refresh_token() -> Optional[str]:
        """Get the current refresh token."""
        creds = Credentials.load()
        return creds.get("refresh_token") if creds else None

    @staticmethod
    def get_user_info() -> Optional[Dict[str, Any]]:
        """Get stored user information."""
        creds = Credentials.load()
        return creds.get("user_info") if creds else None

    @staticmethod
    def is_authenticated() -> bool:
        """Check if user is currently authenticated."""
        creds = Credentials.load()
        return creds is not None and creds.get("access_token") is not None
