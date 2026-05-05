# Implementation Guide - Insighta CLI

## Executive Summary

A professional-grade Command-Line Interface (CLI) for the Insighta Labs+ Profile Intelligence System, featuring:
- **Secure OAuth 2.0 with PKCE** for GitHub authentication
- **Token lifecycle management** with automatic refresh
- **Role-based access control** enforcement
- **Rich terminal UI** with formatted tables and real-time feedback
- **Comprehensive filtering** and natural language search
- **CSV export** functionality
- **Production-ready error handling** and validation

## Implementation Overview

### 1. Core Components

#### Authentication System (auth.py)
**Technology:** OAuth 2.0 with PKCE standard

**Why PKCE?**
- Secure for public clients (no client secret needed)
- Protects against authorization code interception
- Enables local CLI to securely exchange code for tokens
- State parameter prevents CSRF attacks

**Implementation:**
```python
class PKCEFlow:
    # code_verifier = 43-char random string
    # code_challenge = base64(sha256(code_verifier))
    
class OAuthFlow:
    # 1. Generate PKCE parameters
    # 2. Start localhost HTTP server (port 8888)
    # 3. Open browser to GitHub OAuth URL
    # 4. Wait for callback (120s timeout)
    # 5. Exchange code + verifier with backend
    # 6. Return tokens and user info
```

**Security Measures:**
- Callback validates state parameter (prevents CSRF)
- Code verifier prevents code interception
- Tokens stored locally with 0o600 permissions
- HTTP-only for local callback (prevents XSS)

#### Credential Management (config.py)
**Storage:** `~/.insighta/credentials.json` with restricted permissions

**Data Stored:**
```json
{
  "access_token": "JWT/Bearer token",
  "refresh_token": "Refresh token",
  "user_info": {
    "id": "UUID",
    "username": "GitHub username",
    "email": "Email",
    "role": "analyst or admin"
  },
  "expires_at": 1234567890,
  "issued_at": 1234567890
}
```

**Why Local Storage?**
- No server-side session management needed
- Enables offline-capable CLI (in future)
- Tokens available immediately without API call
- supports credential caching

#### Token Management (token_manager.py)
**Strategy:** Automatic refresh with manual fallback

**Token Lifetimes:**
- Access Token: 3 minutes (short-lived, frequent refresh)
- Refresh Token: 5 minutes (session boundary)
- Refresh Threshold: 30 seconds before expiry (proactive refresh)

**Implementation:**
```
When making API request:
1. Check if access token exists
2. If within 30s of expiry:
   a. Send refresh_token to backend
   b. Backend validates and issues new pair
   c. Update local credentials
   d. Retry API request
3. If expired:
   a. Attempt refresh (step 2)
4. If refresh fails:
   a. Clear local credentials
   b. Return error to user
   c. Prompt re-login
```

**Why This Approach?**
- Proactive refresh prevents mid-operation token expiry
- User experience: seamless background refresh
- Terminal stays responsive (no blocking)
- Graceful degradation when refresh fails

#### API Client (api_client.py)
**Pattern:** Single client class with static methods

**Features:**
- Automatic Bearer token injection
- Version header (X-API-Version: 1) support
- Request timeouts (10 seconds default)
- Meaningful error responses
- Rate limit detection

**Implemented Endpoints:**
```python
# Profile Operations
- GET /api/profiles          # List with pagination
- GET /api/profiles/{id}     # Get details
- GET /api/profiles/search   # Natural language search
- POST /api/profiles         # Create (admin only)
- GET /api/profiles/export   # Export to CSV

# Authentication
- POST /auth/refresh         # Get new tokens
- POST /auth/logout          # Invalidate refresh token
```

**Error Handling:**
```
401 → Try refresh → If fails, clear credentials & prompt login
403 → Show permission error (admin-only action)
429 → Show rate limit message
500+ → Show server error
Network error → Show connectivity error
```

#### Command Interface (main.py)
**Framework:** Click (Python's most popular CLI framework)

**Philosophy:** 
- Hierarchical command structure (auth, profiles)
- Intuitive sub-commands (login, logout, whoami)
- Rich option syntax (--filter-name value)
- Comprehensive help (--help at any level)

**Command Structure:**
```
insighta/
├── auth/
│   ├── login         # GitHub OAuth
│   ├── logout        # Invalidate token
│   └── whoami        # Current user info
├── profiles/
│   ├── list          # All profiles (with filters)
│   ├── get <id>      # Profile details
│   ├── search <q>    # NL search
│   ├── create        # New profile (admin)
│   └── export        # To CSV
└── version           # CLI version
```

**User Experience:**
- Loading indicators ("Fetching profiles...")
- Rich tables for data display
- Pagination info (Page 1/10)
- Colored output (✓ Success, ✗ Error)
- Clear error messages

#### Display Utilities (utils.py)
**Library:** Rich (beautiful terminal output)

**Components:**
- `print_success()` - Green checkmark
- `print_error()` - Red X symbol
- `print_info()` - Cyan info icon
- `print_warning()` - Yellow warning icon
- `format_profile_table()` - Columnar profile display
- `format_paginator_info()` - "Page X/Y" display

**Why Rich?**
- Professional appearance
- Consistent with modern CLIs (tilix, lsd)
- Rich tables, formatting, colors
- Easy to extend

### 2. Design Patterns Used

#### Singleton Pattern
**Credentials Class** - All static methods
- Single source of truth for stored data
- Prevents multiple file access
- Clean API: `Credentials.load()`, `Credentials.save()`

#### Factory Pattern
**TokenManager** - Creates/issues tokens
- Centralized token lifecycle
- Consistent refresh logic
- Easy to extend (could add caching layer)

#### Strategy Pattern
**OAuthFlow** - Pluggable authentication
- Can add new providers (GitLab, Google)
- Consistent interface across strategies
- Maintains separation of concerns

#### Adapter Pattern
**APIClient** - Adapts backend responses
- Normalizes error responses
- Handles version headers
- Converts HTTP status to CLI messages

### 3. Security Implementation

#### PKCE Flow (RFC 7636)
```
Vulnerability Protected: Authorization Code Interception Attack

Protection:
1. Client generates code_verifier (43 chars random)
2. Client computes code_challenge = Base64URL(SHA256(code_verifier))
3. Client sends code_challenge to GitHub
4. After user approves, GitHub returns authorization_code
5. Client sends authorization_code + code_verifier to backend
6. Backend verifies: SHA256(code_verifier) == stored code_challenge
7. Only then does backend exchange code for token
```

#### State Parameter (CSRF Protection)
```
Vulnerability Protected: Cross-Site Request Forgery

Protection:
1. CLI generates random state = Base64URL(random(32 bytes))
2. CLI sends state to GitHub OAuth URL
3. GitHub redirects with state parameter in callback
4. CLI verifies: callback_state == original_state
5. If mismatch, reject callback
```

#### File Permissions
```python
# Save with restricted permissions
os.chmod(CREDENTIALS_FILE, 0o600)  # -rw------- (owner only)

# Prevents:
- Other users reading credentials
- World-readable private tokens
- Accidental credential exposure
```

#### Token Expiry
```
- Short-lived access tokens (3 min)
  → Limits damage if token leaked
  → Requires frequent refresh
  
- Refresh token expires (5 min)
  → Session has bounded lifetime
  → Forces re-authentication periodically
  
- Refresh invalidates old tokens
  → Prevents token reuse attacks
  → Each refresh issues new pair
```

### 4. Error Handling Strategy

#### User-Facing Errors
```python
try:
    response = requests.get(url, timeout=10)
    success, data, error = APIClient._handle_response(response)
    if not success:
        print_error(f"Failed: {error}")
except requests.RequestException as e:
    print_error(f"Network error: {str(e)}")
```

#### Graceful Degradation
```python
# Token refresh fails
success, _, _ = TokenManager.refresh_access_token()
if not success:
    Credentials.clear()  # Clear invalid credentials
    print_error("Session expired. Please login again.")
    return
```

#### Validation
```python
if not Credentials.is_authenticated():
    print_error("Not authenticated. Run 'insighta login' first.")
    sys.exit(1)
```

### 5. Performance Considerations

#### Token Caching
- Store tokens locally (avoid API call to verify)
- Check expiry before each request
- Refresh 30s before actual expiry (proactive)

#### Request Timeouts
- 10s timeout prevents hanging
- Fast failure better than slow success
- User can retry if timeout occurs

#### Pagination
- Default limit: 10 results
- Prevents downloading entire dataset
- Server-side filtering when possible

#### Lazy Loading
- Load credentials only when needed
- Load user info only on whoami command
- Avoid unnecessary API calls

### 6. Installation & Distribution

#### Distribution Method: PyPI (Python Package Index)
```bash
# Users install with:
pip install insighta-cli

# CLI becomes available globally:
insighta --help
```

#### Installation Configuration (pyproject.toml)
```toml
[project.scripts]
insighta = "insighta_cli.main:cli"
```

This creates CLI entry point during install.

#### Development Installation
```bash
pip install -e ".[dev]"  # Editable mode with dev dependencies

# Allows:
- Immediate testing of changes
- No reinstall between edits
- Access to pytest, ruff, black
```

### 7. Testing Strategy

#### Unit Tests
```python
# token_manager.py
test_token_expiry_check()
test_save_tokens()

# api_client.py
test_get_headers_with_token()
test_handle_response_success()
test_handle_response_401_unauthorized()

# config.py
test_credentials_save_and_load()
test_credentials_clear()
```

#### Integration Tests
```python
# Mock backend responses
# Test full command execution
# Verify token refresh flow
```

#### CI/CD Pipeline (GitHub Actions)
```yaml
1. Lint: ruff check + black --check
2. Test: pytest on Python 3.9, 3.10, 3.11
3. Build: Build wheel and sdist
4. Coverage: Report code coverage
```

### 8. Documentation

#### README.md - User Documentation
- Feature overview
- Installation instructions
- Quick start guide
- Full command reference
- Configuration
- Troubleshooting

#### ARCHITECTURE.md - Technical Documentation
- System design
- Data flow diagrams
- Security implementation
- Extensibility points
- Token lifecycle
- Error handling

#### QUICKSTART.md - Getting Started
- First 5 minutes guide
- Common commands
- Environment setup
- Troubleshooting tips

#### CONTRIBUTING.md - Developer Guide
- Setup development environment
- Code style (Black, Ruff)
- Testing requirements
- Commit message format
- Pull request process

#### This File (IMPLEMENTATION.md) - Implementation Details
- Design decisions
- Technology choices
- Security reasoning
- Performance optimizations
- Testing strategy

### 9. Code Quality

#### Linting (Ruff)
- Detects common errors
- Enforces PEP 8 style
- 100-char line limit

#### Formatting (Black)
- Consistent code style
- No configuration needed
- Run before commit

#### Type Hints
- Optional but encouraged
- Future: Add mypy for static checking
- Improves code clarity

#### Testing
- >80% coverage target
- Continuous integration on PR
- Manual testing for OAuth flow

### 10. Future Enhancements

#### Phase 2
- [ ] Shell completion scripts (bash, zsh, fish)
- [ ] Configuration profiles support
- [ ] Export formats (JSON, Excel)
- [ ] OAuth provider choices (GitLab, Google)
- [ ] Offline mode with local caching
- [ ] Scheduled token refresh background process

#### Phase 3
- [ ] Interactive REPL mode
- [ ] Command aliases & shortcuts
- [ ] Output templates (custom formatting)
- [ ] Batch operations
- [ ] API rate limit pooling

#### Phase 4
- [ ] GUI mode (optional)
- [ ] Dark/light theme support
- [ ] Plugin system
- [ ] Telemetry & usage analytics

## Key Design Decisions Explained

### Why Click for CLI?
- Most popular Python CLI framework
- Excellent documentation
- Built-in help generation
- Decorator-based elegant syntax
- Widely used in production (pip, git plugins)

### Why Rich for Output?
- Professional appearance
- Rich tables, colors, styles
- Progress bars, spinners
- Renders on all terminals
- Active community

### Why PKCE for OAuth?
- Secure for clients without secrets
- Approved by OAuth 2.0 Security Best Current Practices
- No server-side session management needed
- Standard, widely implemented

### Why Local Credential Storage?
- Fast access without API calls
- User data stays on their machine
- Enables future offline capabilities
- Secure with file permissions (0o600)

### Why 3-Minute Access Tokens?
- Short window limits token misuse
- Balanced with frequent refresh overhead
- Standard for OAuth implementations
- Appropriate for CLI timeout behavior

### Why Start Callback Server on Port 8888?
- High port (>1024) requires no root
- Less likely to conflict with common services
- Configurable via CLI_CALLBACK_PORT env var
- Localhost binding (127.0.0.1) prevents external access

## Conclusion

This CLI implementation provides:

✅ **Security**: PKCE OAuth, token expiry, file permissions  
✅ **Reliability**: Automatic token refresh, graceful error handling  
✅ **Usability**: Rich output, helpful error messages, intuitive commands  
✅ **Performance**: Token caching, request timeouts, pagination  
✅ **Maintainability**: Clean architecture, comprehensive tests, detailed docs  
✅ **Scalability**: Modular design, ready for new features  
✅ **Professional Quality**: Production-ready code, CI/CD pipeline, best practices  

The implementation follows established patterns, prioritizes security, and provides an excellent user experience across all supported operations.
