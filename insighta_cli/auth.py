"""OAuth authentication flow with PKCE support."""

import base64
import hashlib
import html
import os
import secrets
import socket
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from typing import Any, Dict, Optional, Tuple

import requests

from .config import (
    BACKEND_URL,
    CLI_CALLBACK_HOST,
    CLI_CALLBACK_PORT,
    GITHUB_OAUTH_AUTHORIZE,
    OAUTH_SCOPES,
)


class CallbackHandler(BaseHTTPRequestHandler):
    """HTTP request handler for OAuth callback."""

    callback_code: Optional[str] = None
    callback_state: Optional[str] = None
    callback_error: Optional[str] = None

    def do_GET(self):
        """Handle GET request from GitHub OAuth callback."""
        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)

        CallbackHandler.callback_code = params.get("code", [None])[0]
        CallbackHandler.callback_state = params.get("state", [None])[0]
        CallbackHandler.callback_error = params.get("error", [None])[0]

        # Send response to browser
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

        if CallbackHandler.callback_error:
            html = (
                """
            <html>
                <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 50px;">
                    <h1 style="color: #d32f2f;">Authentication Failed</h1>
                    <p>Error: """
                + html.escape(CallbackHandler.callback_error)
                + """</p>
                    <p>You can close this window.</p>
                </body>
            </html>
            """
            )
        else:
            html = """
            <html>
                <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 50px;">
                    <h1 style="color: #4caf50;">Authentication Successful!</h1>
                    <p>You have been authenticated. You can close this window.</p>
                </body>
            </html>
            """

        self.wfile.write(html.encode())

    def log_message(self, format, *args):
        """Suppress HTTP server logs."""
        pass


class PKCEFlow:
    """PKCE (Proof Key for Public Clients) OAuth flow implementation."""

    @staticmethod
    def generate_code_verifier() -> str:
        """Generate a code verifier for PKCE."""
        return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("utf-8").rstrip("=")

    @staticmethod
    def generate_code_challenge(code_verifier: str) -> str:
        """Generate code challenge from code verifier."""
        digest = hashlib.sha256(code_verifier.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest).decode("utf-8").rstrip("=")


class OAuthFlow:
    """Handles GitHub OAuth authentication flow for CLI."""

    @staticmethod
    def _find_free_port() -> int:
        """Find a free port on localhost."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("", 0))
            s.listen(1)
            port = s.getsockname()[1]
        return port

    @staticmethod
    def _start_callback_server(port: int) -> Tuple[HTTPServer, Thread]:
        """Start local HTTP server to receive OAuth callback."""
        server = HTTPServer((CLI_CALLBACK_HOST, port), CallbackHandler)

        def serve():
            server.handle_request()

        thread = Thread(target=serve, daemon=True)
        thread.start()

        return server, thread

    @staticmethod
    def authenticate() -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Execute OAuth flow and return tokens and user info."""
        try:
            # Find a free port for callback
            callback_port = CLI_CALLBACK_PORT
            for offset in range(10):
                try:
                    port = callback_port + offset
                    socket.create_connection((CLI_CALLBACK_HOST, port), timeout=0.1).close()
                except (socket.error, socket.timeout):
                    callback_port = port
                    break

            callback_url = f"http://{CLI_CALLBACK_HOST}:{callback_port}/callback"

            # Generate PKCE parameters
            code_verifier = PKCEFlow.generate_code_verifier()
            code_challenge = PKCEFlow.generate_code_challenge(code_verifier)

            # Generate state for CSRF protection
            state = secrets.token_urlsafe(32)

            # Start callback server
            server, thread = OAuthFlow._start_callback_server(callback_port)

            # Build authorization URL
            auth_params = {
                "client_id": os.getenv("GITHUB_CLIENT_ID", ""),
                "redirect_uri": callback_url,
                "scope": OAUTH_SCOPES,
                "state": state,
                "code_challenge": code_challenge,
                "code_challenge_method": "S256",
            }

            auth_url = f"{GITHUB_OAUTH_AUTHORIZE}?" + urllib.parse.urlencode(auth_params)

            from rich.console import Console

            console = Console()
            console.print("\n[cyan]Opening GitHub authentication in your browser...[/cyan]")

            # Open browser
            webbrowser.open(auth_url)

            # Wait for callback (with timeout)
            timeout = time.time() + 120  # 2 minutes timeout
            while time.time() < timeout:
                if CallbackHandler.callback_error:
                    return False, None, f"Auth error: {CallbackHandler.callback_error}"

                if CallbackHandler.callback_code:
                    received_state = CallbackHandler.callback_state
                    auth_code = CallbackHandler.callback_code

                    # Validate state
                    if received_state != state:
                        return False, None, "State mismatch - potential CSRF attack"

                    # Exchange code for tokens (backend handles this with PKCE)
                    try:
                        token_response = requests.post(
                            f"{BACKEND_URL}/auth/github/callback",
                            json={
                                "code": auth_code,
                                "code_verifier": code_verifier,
                                "redirect_uri": callback_url,
                            },
                            timeout=10,
                        )

                        if token_response.status_code == 200:
                            token_data = token_response.json()
                            if token_data.get("status") == "success":
                                access_token = token_data.get("access_token")
                                refresh_token = token_data.get("refresh_token")
                                user_info = token_data.get("user_info", {})

                                return (
                                    True,
                                    {
                                        "access_token": access_token,
                                        "refresh_token": refresh_token,
                                        "user_info": user_info,
                                    },
                                    None,
                                )

                        error_msg = token_data.get("message", "Unknown error")
                        return False, None, error_msg

                    except requests.RequestException as e:
                        return False, None, f"Failed to exchange code: {str(e)}"

                time.sleep(0.1)

            return False, None, "Authentication timeout - browser callback not received"

        except Exception as e:
            return False, None, f"Authentication error: {str(e)}"
