"""Tests for API client."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from insighta_cli.api_client import APIClient


class TestAPIClient:
    """Test API client functionality."""

    def test_get_headers_without_token(self):
        """Test headers without authentication."""
        with patch("insighta_cli.api_client.TokenManager.get_valid_token", return_value=None):
            headers = APIClient._get_headers()
            assert "Content-Type" in headers
            assert "Authorization" not in headers

    def test_get_headers_with_token(self):
        """Test headers with authentication."""
        with patch(
            "insighta_cli.api_client.TokenManager.get_valid_token",
            return_value="test_token",
        ):
            headers = APIClient._get_headers()
            assert headers["Authorization"] == "Bearer test_token"
            assert headers["X-API-Version"] == "1"

    @patch("insighta_cli.api_client.requests.get")
    def test_get_profiles_success(self, mock_get):
        """Test successful profile retrieval."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "data": [
                {
                    "id": "123",
                    "name": "John Doe",
                    "gender": "male",
                    "age": 28,
                }
            ],
            "page": 1,
            "limit": 10,
            "total": 1,
            "total_pages": 1,
        }
        mock_get.return_value = mock_response

        with patch("insighta_cli.api_client.TokenManager.get_valid_token", return_value="token"):
            success, data, error = APIClient.get_profiles()

        assert success is True
        assert error is None
        assert data["status"] == "success"
        assert len(data["data"]) == 1

    @patch("insighta_cli.api_client.requests.get")
    def test_get_profiles_not_found(self, mock_get):
        """Test 404 profile not found."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.json.return_value = {
            "status": "error",
            "message": "Profile not found",
        }
        mock_get.return_value = mock_response

        with patch("insighta_cli.api_client.TokenManager.get_valid_token", return_value="token"):
            success, data, error = APIClient.get_profiles()

        assert success is False
        assert error is not None

    @patch("insighta_cli.api_client.requests.get")
    def test_get_profiles_rate_limit(self, mock_get):
        """Test rate limit exceeded."""
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_response.json.return_value = {
            "status": "error",
            "message": "Rate limit exceeded",
        }
        mock_get.return_value = mock_response

        with patch("insighta_cli.api_client.TokenManager.get_valid_token", return_value="token"):
            success, data, error = APIClient.get_profiles()

        assert success is False
        assert "Rate limit" in error

    @patch("insighta_cli.api_client.requests.post")
    def test_create_profile_success(self, mock_post):
        """Test successful profile creation."""
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "status": "success",
            "data": {
                "id": "123",
                "name": "John Doe",
                "gender": "male",
                "age": 28,
            },
        }
        mock_post.return_value = mock_response

        with patch("insighta_cli.api_client.TokenManager.get_valid_token", return_value="token"):
            success, data, error = APIClient.create_profile("John Doe")

        assert success is True
        assert error is None
        assert data["status"] == "success"

    @patch("insighta_cli.api_client.requests.post")
    def test_logout_success(self, mock_post):
        """Test successful logout."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        with patch("insighta_cli.config.Credentials.get_refresh_token", return_value="token"):
            with patch("insighta_cli.api_client.TokenManager.get_valid_token", return_value="token"):
                success, error = APIClient.logout()

        assert success is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
