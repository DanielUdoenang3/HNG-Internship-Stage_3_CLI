# Insighta CLI - System Architecture & Design

## Overview

Insighta CLI is a command-line interface for the Insighta Labs+ Profile Intelligence System. It implements secure OAuth authentication with PKCE, token lifecycle management, and role-based access control while maintaining consistency with the backend API.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        User                                     │
└─────────────────────────────────────────────────────────────────┘
                            │
                    insighta auth login
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CLI Main Module                              │
│                      (main.py)                                  │
│  - Command routing & parsing with Click                         │
│  - User-facing commands (auth, profiles)                        │
│  - Output formatting                                            │
└─────────────────────────────────────────────────────────────────┘
                            │
         ┌──────────────────┼──────────────────┐
         ▼                  ▼                  ▼
    ┌─────────┐        ┌──────────┐       ┌─────────────┐
    │  Auth   │        │   API    │       │Credentials  │
    │Flow     │        │  Client  │       │Management   │
    │         │        │          │       │             │
    │1.PKCE   │        │- GET/POST│       │- Load/Save  │
    │2.OAuth  │        │- Headers │       │- Clear      │
    │3.Token  │        │- Errors  │       │- Validate   │
    └─────────┘        └──────────┘       └─────────────┘
         │                  │                  │
         │                  │                  ▼
         │                  │            ┌──────────────┐
         │                  │            │Token Manager │
         │                  │            │              │
         │                  │            │- Refresh     │
         │                  │            │- Validate    │
         │                  │            │- Auto-renew  │
         │                  │            └──────────────┘
         │                  │                  │
         └──────────────────┼──────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │   Local Credentials Storage           │
        │   ~/.insighta/credentials.json        │
        │                                       │
        │   - access_token (3 min)              │
        │   - refresh_token (5 min)             │
        │   - user_info                         │
        │   - expires_at                        │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │     Backend API                       │
        │   /api/profiles/*                     │
        │   /auth/*                             │
        │                                       │
        │   - Authentication                    │
        │   - Authorization                     │
        │   - Pagination                        │
        │   - Filtering & Search                │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │     GitHub OAuth                      │
        │                                       │
        │   - User authentication               │
        │   - Profile information               │
        └───────────────────────────────────────┘
```

## Module Structure

### 1. **main.py** - Command Interface
Implements all user-facing commands using Click framework.

**Responsibilities:**
- Parse command-line arguments
- Validate authentication state
- Call appropriate API/auth methods
- Format and display output
- Handle errors gracefully

**Command Groups:**
- `auth`: Login, logout, whoami
- `profiles`: List, get, search, create, export
- `version`: Display CLI version

### 2. **auth.py** - OAuth Authentication
Implements PKCE (Proof Key for Public Clients) OAuth 2.0 flow.

**Key Components:**

**PKCEFlow:**
```python
- generate_code_verifier()      # 43-char random string
- generate_code_challenge()     # SHA256(code_verifier)
```

**OAuthFlow:**
```python
- authenticate()                # Main OAuth flow
  - Start callback server
  - Generate PKCE params
  - Open browser
  - Wait for callback
  - Exchange code for tokens
```

**CallbackHandler:**
```python
- handles GET /callback
- Extracts auth code from URL
- Validates state (CSRF protection)
- Signals main flow when complete
```

**Security Features:**
- State parameter prevents CSRF attacks
- Code verifier prevents authorization code interception
- HTTPS required for production
- Callback via localhost only

### 3. **config.py** - Configuration & Credentials
Manages configuration, environment variables, and local credential storage.

**Credentials Class:**
```python
- save(data)                    # Save to ~/.insighta/credentials.json
- load()                        # Load from credentials file
- clear()                       # Delete credentials
- get_access_token()            # Get current access token
- get_refresh_token()           # Get refresh token
- get_user_info()               # Get cached user info
- is_authenticated()            # Check if logged in
```

**Storage Security:**
- File permissions: 0o600 (owner read/write only)
- JSON format with all fields
- Cleared on logout

### 4. **token_manager.py** - Token Lifecycle
Handles token validation, refresh, and auto-renewal.

**TokenManager Class:**
```python
- is_token_expired(token)       # Check if within 30s of expiry
- refresh_access_token()        # Get new tokens from backend
- get_valid_token()             # Get token, refreshing if needed
- save_tokens()                 # Save new token pair
```

**Token Lifecycle:**
```
1. User logs in → receives access + refresh tokens
2. Access token expires in 3 min → auto-refresh
3. Backend validates refresh token
4. Issue new access + refresh tokens
5. If refresh fails → prompt re-login
6. On logout → invalidate refresh token
```

### 5. **api_client.py** - Backend Communication
Handles all HTTP communication with the backend API.

**APIClient Class:**

**Profile Operations:**
```python
- get_profiles()                # List with filters
- get_profile(id)               # Get one profile
- search_profiles(query)        # Natural language search
- create_profile(name)          # Create profile (admin)
- export_profiles()             # Export to CSV
```

**Authentication:**
```python
- get_whoami()                  # Get current user info
- logout()                      # Server-side logout
```

**Features:**
- Automatic authorization header injection
- API version header (1.0) for profiles
- Request/response timeout (10s default)
- Error handling with meaningful messages
- Rate limit detection (429 responses)
- Auto-refresh on 401 Unauthorized

### 6. **utils.py** - Display & Formatting
Utilities for formatting output and user feedback.

**Display Functions:**
```python
- print_success(msg)            # ✓ Green success
- print_error(msg)              # ✗ Red error
- print_info(msg)               # ℹ Cyan info
- print_warning(msg)            # ⚠ Yellow warning
```

**Formatting Functions:**
```python
- format_table(data, cols)      # Rich table output
- format_profile_table()        # Specific profile formatting
- format_paginator_info()       # Page info display
- format_date()                 # Timestamp formatting
```

## Authentication Flow Detailed

### Flow 1: OAuth PKCE in CLI

```
User                 CLI                    GitHub              Backend
  │                  │                        │                   │
  ├──insighta auth login─→│                        │                   │
  │                  │─1. Generate PKCE──────→│                   │
  │                  │   params               │                   │
  │                  │<─2. User redirected────│                   │
  │◄──browser opens──┤                        │                   │
  │   (GitHub)       │                        │                   │
  │                  │                        │                   │
  ├──authenticate──→ │                        │                   │
  │ (grant access)  │◄────── GitHub Callback ──────────────────│
  │                  │   with auth code       │                   │
  │                  │                        │                   │
  │                  ├─3. Send code + verifier────────────────→│
  │                  │                        │                   │
  │                  │◄────── Access + Refresh Token ─────────│
  │                  │                        │                   │
  │◄─Success message─┤                        │                   │
  │                  │                        │                   │
```

### Flow 2: Token Refresh

```
CLI (making request)     Backend
      │                    │
      ├─ Check token expiry
      │
      ├─ If expired:
      │  ├─ Send refresh_token ───→
      │  │
      │  │  ← Validate refresh token
      │  │  ← Issue new tokens
      │  │
      │  ◄─ New access + refresh ─
      │  │
      │  ├─ Update local storage
      │  │
      │  ├─ Retry original request ───→
      │  │
      │  ◄─ Response
      │
      ├─ If not expired:
      │  ├─ Use current token ─────→
      │  │
      │  ◄─ Response
      │
```

## Error Handling Strategy

### Authentication Errors (4xx)

```
Status  Error                      Action
─────   ─────                      ──────
401     Unauthorized              Attempt refresh, or re-login
403     Forbidden                 Insufficient permissions
429     Rate Limited              Backoff and retry
```

### Network Errors

```
Condition              Action
─────────              ──────
No connectivity        Show network error message
Timeout (>10s)         Retry with backoff
DNS resolution fail    Check BACKEND_URL config
```

### Validation Errors

```
Condition              Message
─────────              ───────
Invalid page/limit     Show bounds
Invalid filters        Show valid options
Missing required args  Show usage
```

## Token Lifecycle Timeline

```
Time    Access Token              Refresh Token           Action
────    ────────────              ─────────────           ──────
 0s     │───────────────────────  │──────────────────────  Issued
 1m     │  (valid)                │  (valid)
 2min   │  (valid)                │  (valid)
 2:55s  │⚠ Within 30s of expiry   │  (valid)              Auto-refresh
 3m     │  EXPIRED                │  (valid)              Send refresh
 3:01s  │  EXPIRED                │  INVALIDATED          New pair issued
        │───────────────────────  │──────────────────────  (from refresh)
 4m     │  (new token, valid)     │  (new token, valid)
 5m     │  (valid)                │⚠ Within 30s of expiry
 5:30s  │  EXPIRED                │  EXPIRED              Prompt re-login
        │  (unusable)             │  (unusable)
```

## Data Flow Examples

### Example 1: List Profiles with Filters

```
User Input:
$ insighta profiles list --country NG --min-age 25 --page 1 --limit 10

│
├─ main.py processes arguments
├─ Validates authentication (checks Credentials)
├─ Calls APIClient.get_profiles()
│
├─ api_client.py:
│  ├─ Get valid token (via TokenManager)
│  ├─ Build query parameters
│  ├─ Add X-API-Version: 1 header
│  ├─ Make GET /api/profiles?country=NG&min_age=25&page=1&limit=10
│
├─ Backend:
│  ├─ Validate token and user role
│  ├─ Apply filters
│  ├─ Sort and paginate
│  ├─ Return JSON response
│
├─ api_client.py processes response
├─ main.py formats as table
├─ Display with pagination info
│
Output:
┌─────────────┐
│ Profile     │
│ Table       │
└─────────────┘
Page 1/5 | Showing 1-10 of 47 results
```

### Example 2: Export to CSV

```
User Input:
$ insighta profiles export --format csv --country NG --gender male

│
├─ Validate authenticity
├─ Validate admin role (if required)
├─ Call APIClient.export_profiles()
│
├─ api_client.py:
│  ├─ Build query: ?format=csv&country=NG&gender=male
│  ├─ Make GET /api/profiles/export
│  ├─ Receives raw CSV content
│
├─ main.py:
│  ├─ Generate filename: profiles_20240115_103000.csv
│  ├─ Write to current directory
│  ├─ Display success message
│
Output:
✓ Profiles exported to profiles_20240115_103000.csv
```

## Security Considerations

### 1. PKCE (Proof Key for Public Clients)
- Prevents authorization code interception
- State parameter prevents CSRF
- Localhost callback prevents network exposure

### 2. Token Storage
- File permissions 0o600 (owner only)
- Not accessible by other users
- Cleared immediately on logout

### 3. Token Transmission
- Bearer token in Authorization header
- HTTPS enforced (in production)
- Token refresh immediately invalidates old token

### 4. Session Management
- 3-minute access token lifetime (short-lived)
- 5-minute refresh token lifetime (expires session)
- Automatic refresh maintains UX
- Manual re-login after session expires

## Performance Optimizations

### 1. Token Caching
- Access tokens cached locally with expiry time
- Reduces authentication overhead
- Refresh threshold: 30s before expiry

### 2. Request Timeouts
- 10s default timeout for API requests
- Prevents hanging on slow networks
- Fast failure for unreachable servers

### 3. Pagination
- Default limit: 10 results
- Max limit: 100 results
- Reduces memory usage for large datasets

## Extensibility Points

### Adding New Commands
1. Add function in `main.py` with `@cli.command()` decorator
2. Use `@click.option()` for parameters
3. Call appropriate API method
4. Format output with utils

### Adding New Filters
1. Update backend API schema
2. Add option to `list_profiles()` command
3. Pass parameter to `APIClient.get_profiles()`
4. Backend applies filter

### Adding New OAuth Providers
1. Create new flow in `auth.py`
2. Implement similar PKCE/callback pattern
3. Update config to support choice
4. Handle provider-specific differences

## Testing Strategy

### Unit Tests
- Token manager: expiry, refresh, save/load
- API client: request building, response handling
- Credentials: file I/O, encryption simulation

### Integration Tests
- Full OAuth flow with mock GitHub
- Token exchange and storage
- CLI command execution

### End-to-End Tests
- Real backend communication
- Actual GitHub OAuth (in testing environment)
- Profile listing and export

## Deployment Consideration

### Local Development
```
BACKEND_URL=http://localhost:8000
CLI installed with: pip install -e .
```

### Production
```
BACKEND_URL=https://api.insightlabs.io
Published on PyPI: pip install insighta-cli
```

---

This architecture ensures:
✅ Security through OAuth PKCE  
✅ Reliability through token management  
✅ Usability through clear error handling  
✅ Scalability through modular design  
✅ Maintainability through clear separation of concerns
