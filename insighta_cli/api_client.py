"""API client for communicating with Insighta Labs+ backend."""

from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlencode

import requests

from .config import BACKEND_URL, Credentials
from .token_manager import TokenManager


class APIClient:
    """Handles all HTTP requests to the backend API."""

    API_VERSION = "1"

    @staticmethod
    def _get_headers(include_version: bool = True) -> Dict[str, str]:
        """Get headers for API requests."""
        headers = {
            "Content-Type": "application/json",
        }

        # Add authentication header if available
        token = TokenManager.get_valid_token()
        if token:
            headers["Authorization"] = f"Bearer {token}"

        # Add API version header for profile endpoints
        if include_version:
            headers["X-API-Version"] = APIClient.API_VERSION

        return headers

    @staticmethod
    def _handle_response(response: requests.Response) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """Handle API response and return success, data, and error message."""
        try:
            data = response.json()
        except ValueError:
            data = {}

        if response.status_code == 401:
            # Unauthorized - try to refresh token
            success, _, _ = TokenManager.refresh_access_token()
            if not success:
                Credentials.clear()
                return False, {}, "Session expired. Please run 'insighta login' again."
            return False, data, data.get("message", "Unauthorized")

        if response.status_code == 429:
            return False, {}, "Rate limit exceeded. Please try again later."

        if response.status_code == 403:
            return False, {}, "Access denied. You don't have permission for this action."

        if 400 <= response.status_code < 500:
            message = data.get("message", f"Client error: {response.status_code}")
            return False, data, message

        if response.status_code >= 500:
            return False, {}, f"Server error: {response.status_code}"

        if response.status_code in (200, 201):
            return True, data, None

        return False, data, "Unknown error occurred"

    @staticmethod
    def get_profiles(
        page: int = 1,
        limit: int = 10,
        gender: Optional[str] = None,
        country: Optional[str] = None,
        age_group: Optional[str] = None,
        min_age: Optional[int] = None,
        max_age: Optional[int] = None,
        sort_by: Optional[str] = None,
        order: str = "asc",
    ) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """Fetch profiles with filtering and pagination."""
        params = {
            "page": page,
            "limit": limit,
        }

        if gender:
            params["gender"] = gender
        if country:
            params["country"] = country
        if age_group:
            params["age_group"] = age_group
        if min_age is not None:
            params["min_age"] = min_age
        if max_age is not None:
            params["max_age"] = max_age
        if sort_by:
            params["sort_by"] = sort_by
        if order:
            params["order"] = order

        url = f"{BACKEND_URL}/api/profiles?{urlencode(params)}"

        try:
            response = requests.get(url, headers=APIClient._get_headers(), timeout=10)
            return APIClient._handle_response(response)
        except requests.RequestException as e:
            return False, {}, f"Network error: {str(e)}"

    @staticmethod
    def get_profile(profile_id: str) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """Fetch a single profile by ID."""
        url = f"{BACKEND_URL}/api/profiles/{profile_id}"

        try:
            response = requests.get(url, headers=APIClient._get_headers(), timeout=10)
            return APIClient._handle_response(response)
        except requests.RequestException as e:
            return False, {}, f"Network error: {str(e)}"

    @staticmethod
    def search_profiles(
        query: str, page: int = 1, limit: int = 10
    ) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """Search profiles using natural language query."""
        params = {
            "q": query,
            "page": page,
            "limit": limit,
        }

        url = f"{BACKEND_URL}/api/profiles/search?{urlencode(params)}"

        try:
            response = requests.get(url, headers=APIClient._get_headers(), timeout=10)
            return APIClient._handle_response(response)
        except requests.RequestException as e:
            return False, {}, f"Network error: {str(e)}"

    @staticmethod
    def create_profile(name: str) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """Create a new profile."""
        url = f"{BACKEND_URL}/api/profiles"
        payload = {"name": name}

        try:
            response = requests.post(
                url,
                json=payload,
                headers=APIClient._get_headers(),
                timeout=10,
            )
            return APIClient._handle_response(response)
        except requests.RequestException as e:
            return False, {}, f"Network error: {str(e)}"

    @staticmethod
    def export_profiles(
        format: str = "csv",
        gender: Optional[str] = None,
        country: Optional[str] = None,
        age_group: Optional[str] = None,
        min_age: Optional[int] = None,
        max_age: Optional[int] = None,
        sort_by: Optional[str] = None,
        order: str = "asc",
    ) -> Tuple[bool, str, Optional[str]]:
        """Export profiles as CSV."""
        params = {
            "format": format,
        }

        if gender:
            params["gender"] = gender
        if country:
            params["country"] = country
        if age_group:
            params["age_group"] = age_group
        if min_age is not None:
            params["min_age"] = min_age
        if max_age is not None:
            params["max_age"] = max_age
        if sort_by:
            params["sort_by"] = sort_by
        if order:
            params["order"] = order

        url = f"{BACKEND_URL}/api/profiles/export?{urlencode(params)}"

        try:
            response = requests.get(
                url,
                headers=APIClient._get_headers(include_version=False),
                timeout=30,
            )

            if response.status_code == 200:
                return True, response.text, None

            return False, "", "Failed to export profiles"
        except requests.RequestException as e:
            return False, "", f"Network error: {str(e)}"

    @staticmethod
    def get_whoami() -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """Get current user information."""
        creds = Credentials.load()
        if not creds or not creds.get("user_info"):
            return False, {}, "Not authenticated"

        return True, creds.get("user_info", {}), None

    @staticmethod
    def logout() -> Tuple[bool, Optional[str]]:
        """Logout and invalidate refresh token."""
        refresh_token = Credentials.get_refresh_token()
        if not refresh_token:
            return True, None

        url = f"{BACKEND_URL}/auth/logout"

        try:
            response = requests.post(
                url,
                json={"refresh_token": refresh_token},
                headers=APIClient._get_headers(include_version=False),
                timeout=10,
            )

            if response.status_code == 200:
                return True, None

            return False, "Failed to logout on server"
        except requests.RequestException:
            # Even if server logout fails, clear local credentials
            return True, None
