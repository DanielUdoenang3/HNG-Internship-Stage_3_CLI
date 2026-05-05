"""Test suite for Insighta CLI."""

import pytest
from unittest.mock import Mock, patch
from insighta_cli.config import Credentials
from insighta_cli.token_manager import TokenManager
import time


@pytest.fixture
def mock_credentials():
    """Fixture for mock credentials."""
    return {
        "access_token": "test_access_token",
        "refresh_token": "test_refresh_token",
        "user_info": {
            "id": "123",
            "username": "testuser",
            "email": "test@example.com",
            "role": "analyst",
        },
        "expires_at": time.time() + 180,
        "issued_at": time.time(),
    }


class TestCredentials:
    """Test credential management."""

    def test_credentials_initialization(self):
        """Test that credentials directory is created."""
        from insighta_cli.config import INSIGHTA_HOME

        assert INSIGHTA_HOME.exists()

    def test_credentials_save_and_load(self, mock_credentials, tmp_path, monkeypatch):
        """Test saving and loading credentials."""
        # Mock the credentials file path
        monkeypatch.setattr(
            "insighta_cli.config.CREDENTIALS_FILE",
            tmp_path / "credentials.json",
        )

        # Save credentials
        Credentials.save(mock_credentials)

        # Load credentials
        loaded = Credentials.load()
        assert loaded is not None
        assert loaded["access_token"] == "test_access_token"
        assert loaded["user_info"]["username"] == "testuser"

    def test_credentials_clear(self, mock_credentials, tmp_path, monkeypatch):
        """Test clearing credentials."""
        cred_file = tmp_path / "credentials.json"
        monkeypatch.setattr("insighta_cli.config.CREDENTIALS_FILE", cred_file)

        # Save and clear
        Credentials.save(mock_credentials)
        assert cred_file.exists()

        Credentials.clear()
        assert not cred_file.exists()

    def test_is_authenticated(self, mock_credentials, tmp_path, monkeypatch):
        """Test authentication check."""
        cred_file = tmp_path / "credentials.json"
        monkeypatch.setattr("insighta_cli.config.CREDENTIALS_FILE", cred_file)

        # Not authenticated initially
        assert not Credentials.is_authenticated()

        # After saving
        Credentials.save(mock_credentials)
        assert Credentials.is_authenticated()


class TestTokenManager:
    """Test token management and refresh."""

    def test_token_expiry_check(self, mock_credentials):
        """Test token expiry detection."""
        # Not expired
        mock_credentials["expires_at"] = time.time() + 100
        assert not TokenManager.is_token_expired(mock_credentials)

        # Expired
        mock_credentials["expires_at"] = time.time() - 100
        assert TokenManager.is_token_expired(mock_credentials)

    def test_save_tokens(self, tmp_path, monkeypatch):
        """Test saving tokens."""
        cred_file = tmp_path / "credentials.json"
        monkeypatch.setattr("insighta_cli.config.CREDENTIALS_FILE", cred_file)

        user_info = {
            "username": "testuser",
            "email": "test@example.com",
            "role": "analyst",
        }

        TokenManager.save_tokens(
            "access_token_123", "refresh_token_456", user_info
        )

        creds = Credentials.load()
        assert creds["access_token"] == "access_token_123"
        assert creds["refresh_token"] == "refresh_token_456"
        assert creds["user_info"] == user_info


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
