# Insighta CLI - Profile Intelligence System

A secure, feature-rich command-line interface for accessing Insighta Labs+ Profile Intelligence System. Built with Python and Click, featuring GitHub OAuth authentication, role-based access control, and advanced profile querying capabilities.

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Authentication](#authentication)
- [Commands](#commands)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [Token Management](#token-management)
- [Error Handling](#error-handling)
- [Development](#development)

## Features

✅ **Secure GitHub OAuth** - PKCE-based authentication flow  
✅ **Token Management** - Automatic token refresh with 3-minute access token lifetime  
✅ **Role-Based Access** - Admin and analyst roles with appropriate permissions  
✅ **Rich Output** - Beautiful, formatted table output for all data  
✅ **Advanced Filtering** - Filter by gender, country, age group, and age range  
✅ **Natural Language Search** - Search profiles using natural language queries  
✅ **CSV Export** - Export filtered profiles to CSV format  
✅ **Pagination** - Navigate large datasets with page and limit controls  
✅ **Global Installation** - Works from any directory after installation  

## Installation

### System Requirements

- Python 3.9 or higher
- pip (Python package installer)

### Install from Source

```bash
# Clone or download the repository
cd path/to/cli

# Install in development mode (recommended for development)
pip install -e .

# Or install normally
pip install .
```

After installation, the `insighta` command will be available globally:

```bash
insighta --help
```

### Verify Installation

```bash
insighta version
```

## Quick Start

### 1. Login

```bash
insighta login
# or
insighta auth login
```

This opens GitHub OAuth in your browser. Complete the authentication flow, and your credentials are securely stored locally.

### 2. Check Your Identity

```bash
insighta whoami
# or
insighta auth whoami
```

### 3. List Profiles

```bash
insighta profiles list
```

### 4. Search Profiles

```bash
insighta profiles search "young males from Nigeria"
```

### 5. Export Results

```bash
insighta profiles export --format csv --country NG --min-age 25
```

### 6. Logout

```bash
insighta logout
# or
insighta auth logout
```

## Authentication

### OAuth Flow with PKCE

The CLI implements a secure OAuth 2.0 flow with PKCE (Proof Key for Public Clients) to prevent account hijacking:

```
1. User runs: insighta login
2. CLI generates:
   - state: Random string for CSRF protection
   - code_verifier: 43-character random string (PKCE secret)
   - code_challenge: SHA256 hash of code_verifier
3. CLI starts local HTTP server on port 8888
4. Browser opens GitHub OAuth page
5. User authenticates
6. GitHub redirects to: http://127.0.0.1:8888/callback
7. CLI captures callback, validates state
8. CLI exchanges code + code_verifier with backend
9. Backend verifies with GitHub and returns tokens
10. CLI stores tokens locally at ~/.insighta/credentials.json
```

### Token Lifecycle

- **Access Token**: 3-minute lifetime, used for API requests
- **Refresh Token**: 5-minute lifetime, used to obtain new access tokens
- **Auto-Refresh**: When access token expires, CLI automatically refreshes using refresh token
- **Session Expiry**: If refresh token expires, user must login again

### Credentials Storage

Credentials are stored at `~/.insighta/credentials.json` with restricted permissions (0o600):

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "user_info": {
    "id": "uuid",
    "username": "username",
    "email": "user@example.com",
    "role": "analyst"
  },
  "expires_at": 1234567890,
  "issued_at": 1234567890
}
```

## Commands

### Authentication Commands

#### `insighta login` / `insighta auth login`

Authenticate using GitHub OAuth.

```bash
insighta login
# or
insighta auth login
```

**Output:**
```
ℹ Opening GitHub authentication in your browser...
✓ Successfully logged in as @username
```

#### `insighta logout` / `insighta auth logout`

Logout and invalidate your refresh token.

```bash
insighta logout
# or
insighta auth logout
```

**Output:**
```
✓ Logged out successfully
```

#### `insighta whoami` / `insighta auth whoami`

Display current user information.

```bash
insighta whoami
# or
insighta auth whoami
```

**Output:**
```
Current User:
┌───────────┬──────────────┐
│ Field     │ Value        │
├───────────┼──────────────┤
│ Username  │ john_doe     │
│ Email     │ john@example │
│ Role      │ analyst      │
│ GitHub ID │ 12345678     │
└───────────┴──────────────┘
```

### Profile Commands

#### `insighta profiles list`

List profiles with optional filtering and sorting.

```bash
# All profiles (page 1, 10 results)
insighta profiles list

# Specific page and limit
insighta profiles list --page 2 --limit 20

# Filter by gender
insighta profiles list --gender male

# Filter by country
insighta profiles list --country NG

# Filter by age group
insighta profiles list --age-group adult

# Filter by age range
insighta profiles list --min-age 25 --max-age 40

# Sort by field
insighta profiles list --sort-by age --order desc

# Combine filters
insighta profiles list --country NG --age-group adult --sort-by age --order desc
```

**Output:**
```
│ id                                   │ name              │ gender │ gender_probability │ age │ age_group │ country_name   │ country_probability │
├──────────────────────────────────────┼───────────────────┼────────┼────────────────────┼─────┼───────────┼────────────────┼─────────────────────┤
│ 01abc8c1-0000-0000-0000-000000000001 │ John Doe          │ male   │ 0.95               │ 28  │ adult     │ United States  │ 0.92                │
│ 01abc8c1-0000-0000-0000-000000000002 │ Jane Smith        │ female │ 0.97               │ 31  │ adult     │ Nigeria        │ 0.88                │
└──────────────────────────────────────┴───────────────────┴────────┴────────────────────┴─────┴───────────┴────────────────┴─────────────────────┘

Page 1/10 | Showing 1-10 of 95 results
```

#### `insighta profiles get <id>`

Get detailed information about a specific profile.

```bash
insighta profiles get 01abc8c1-0000-0000-0000-000000000001
```

**Output:**
```
Profile Details:
┌──────────────────────┬──────────────────────────┐
│ Field                │ Value                    │
├──────────────────────┼──────────────────────────┤
│ ID                   │ 01abc8c1-...             │
│ Name                 │ John Doe                 │
│ Gender               │ male                     │
│ Gender Probability   │ 95.00%                   │
│ Age                  │ 28                       │
│ Age Group            │ adult                    │
│ Country              │ United States            │
│ Country Code         │ US                       │
│ Country Probability  │ 92.00%                   │
│ Created At           │ 2024-01-15 10:30:00      │
└──────────────────────┴──────────────────────────┘
```

#### `insighta profiles search <query>`

Search profiles using natural language.

```bash
# Search for young males from Nigeria
insighta profiles search "young males from Nigeria"

# Search for senior females from USA
insighta profiles search "females age 60+ from United States"

# Combine with pagination
insighta profiles search "adults from Canada" --page 2 --limit 20
```

**Output:** Same format as `profiles list`

#### `insighta profiles create --name <NAME>`

Create a new profile (admin only).

```bash
insighta profiles create --name "Harriet Tubman"

# Or with prompt
insighta profiles create
# Profile name: Harriet Tubman
```

**Output:**
```
✓ Profile created successfully!

Created Profile:
┌───────────┬────────────────┐
│ Field     │ Value          │
├───────────┼────────────────┤
│ ID        │ 01abc8c1-...   │
│ Name      │ Harriet Tubman │
│ Gender    │ female         │
│ Age       │ 43             │
│ Country   │ United States  │
└───────────┴────────────────┘
```

#### `insighta profiles export --format csv`

Export profiles to CSV file.

```bash
# Export all profiles
insighta profiles export --format csv

# Export with filters
insighta profiles export --format csv --country NG --gender male

# Export with advanced filters
insighta profiles export --format csv --country NG --age-group adult --min-age 25 --max-age 40 --sort-by age --order desc
```

**Output:**
```
✓ Profiles exported to profiles_20240115_103000.csv
```

**CSV Format:**
```csv
id,name,gender,gender_probability,age,age_group,country_id,country_name,country_probability,created_at
01abc8c1-...,John Doe,male,0.95,28,adult,US,United States,0.92,2024-01-15T10:30:00Z
01abc8c2-...,Jane Smith,female,0.97,31,adult,NG,Nigeria,0.88,2024-01-15T10:35:00Z
```

## Configuration

### Environment Variables

Create a `.env` file in the CLI directory or set environment variables:

```bash
# Backend API URL
BACKEND_URL=http://localhost:8000           # Development
BACKEND_PROD_URL=https://api.insightlabs.io  # Production

# GitHub OAuth (backend only)
GITHUB_CLIENT_ID=your_client_id

# CLI Configuration
CLI_CALLBACK_HOST=127.0.0.1    # Localhost for OAuth callback
CLI_CALLBACK_PORT=8888          # Port for local callback server
```

### Configuration Files

```
~/.insighta/
├── credentials.json          # Stored tokens and user info
```

## Architecture

### Component Structure

```
insighta_cli/
├── __init__.py              # Package metadata
├── main.py                  # CLI entry point and command definitions
├── auth.py                  # OAuth 2.0 PKCE flow implementation
├── config.py                # Configuration and credentials management
├── token_manager.py         # Token lifecycle and refresh logic
├── api_client.py            # HTTP client for backend API
└── utils.py                 # Display formatting and utilities
```

### Authentication Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     User                                        │
└─────────────────────────────────────────────────────────────────┘
                            │
                    insighta login
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CLI Application                              │
│  1. Generate PKCE parameters (state, code_verifier,             │
│     code_challenge)                                             │
│  2. Start local HTTP server :8888                               │
│  3. Open browser to GitHub OAuth                                │
│  4. Wait for callback                                           │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  GitHub OAuth                                   │
│  User authenticates and grants permissions                      │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│            CLI (Callback Handler)                               │
│  1. Capture authorization code                                  │
│  2. Validate state                                              │
│  3. Send code + code_verifier to backend                        │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Backend API                                     │
│  1. Exchange code with GitHub using PKCE                        │
│  2. Get access token from GitHub                                │
│  3. Fetch user info from GitHub                                 │
│  4. Create/update user in database                              │
│  5. Issue access & refresh tokens                               │
│  6. Return tokens to CLI                                        │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│            CLI (Token Storage)                                  │
│  1. Save access token, refresh token, user info                 │
│  2. Store in ~/.insighta/credentials.json                       │
│  3. Display success message                                     │
└─────────────────────────────────────────────────────────────────┘
```

## Token Management

### Automatic Token Refresh

```python
# When making API requests:
1. Check if access token is expired (within 30s of expiry)
2. If expired:
   a. Send refresh token to backend
   b. Backend validates and issues new tokens
   c. CLI updates stored credentials
   d. Retry API request with new token
3. If refresh fails:
   a. Clear local credentials
   b. Prompt user to login again
```

### Token Expiry Strategy

```
Access Token:  ├─ 3 minutes ─┤
               ├─ Used for API requests
               ├─ Refreshed automatically

Refresh Token: ├─ 5 minutes ─┤
               ├─ Used to get new access token
               ├─ Invalidated after use
               └─ New refresh token issued on refresh
```

## Error Handling

### Common Errors and Resolution

#### 1. **"Not authenticated. Run 'insighta login' first."**
```bash
# Solution: Authenticate first
insighta login
# or
insighta auth login
```

#### 2. **"Session expired. Please run 'insighta login' again."**
```bash
# Solution: Refresh token expired, need to login again
insighta login
# or
insighta auth login
```

#### 3. **"Access denied. You don't have permission for this action."**
```
# Reason: Insufficient role permissions
# - Only admin can create profiles
# - Only analysts and admins can read profiles
# Contact your administrator for role promotion
```

#### 4. **"Rate limit exceeded. Please try again later."**
```
# Reason: Too many requests
# Limits:
# - Auth endpoints: 10 requests/minute
# - Other endpoints: 60 requests/minute
# Solution: Wait a minute before retrying
```

#### 5. **"Network error"**
```bash
# Solution: Check backend is running
# Development: http://localhost:8000
# Production: https://api.insightlabs.io
```

## Development

### Setup Development Environment

```bash
# Clone repository
git clone <repo-url>
cd cli

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"

# Run linter
ruff check insighta_cli/

# Format code
black insighta_cli/

# Run tests
pytest tests/
```

### Project Structure

```
cli/
├── pyproject.toml              # Project configuration
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── insighta_cli/
│   ├── __init__.py
│   ├── main.py                 # CLI commands
│   ├── auth.py                 # OAuth flow
│   ├── config.py               # Configuration
│   ├── token_manager.py        # Token management
│   ├── api_client.py           # API client
│   └── utils.py                # Utilities
└── tests/
    ├── __init__.py
    ├── test_auth.py
    ├── test_api_client.py
    └── test_token_manager.py
```

### Key Dependencies

- **click**: CLI framework
- **requests**: HTTP client
- **rich**: Terminal output formatting
- **python-dotenv**: Environment variable management

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=insighta_cli

# Run specific test
pytest tests/test_auth.py
```

### Commit Message Format

Follow conventional commits:

```
feat(auth): add PKCE OAuth flow
fix(cli): handle token refresh
docs(readme): update authentication section
test(api): add test cases for API client
```

## API Endpoints Used

All endpoints require authentication via Bearer token:

```
GET    /api/profiles                   # List profiles
GET    /api/profiles/{id}              # Get profile
GET    /api/profiles/search            # Search profiles
POST   /api/profiles                   # Create profile (admin)
GET    /api/profiles/export            # Export profiles

GET    /auth/github                    # GitHub OAuth redirect
GET    /auth/github/callback           # OAuth callback handler
POST   /auth/refresh                   # Refresh access token
POST   /auth/logout                    # Logout
```

## Troubleshooting

### Installation Issues

**"insighta command not found"**
```bash
# Reinstall in development mode
pip install -e .

# Verify installation
pip show insighta-cli
```

**Permission denied on credentials file**
```bash
# Fix permissions
chmod 600 ~/.insighta/credentials.json
```

### Authentication Issues

**OAuth callback timeout**
```
- Ensure port 8888 is not blocked by firewall
- Check network connection
- Try again in a new browser tab
```

**"State mismatch" error**
```
- This indicates a potential CSRF attack
- Try logging in again
- Check system clock is synchronized
```

### API Issues

**"API version header required"**
```
- The CLI automatically includes X-API-Version: 1
- This error suggests backend version mismatch
- Update to latest CLI version
```

**"Backend unreachable"**
```bash
# Check backend URL
echo $BACKEND_URL

# Test connectivity
curl http://localhost:8000/health
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues, feature requests, or questions:
- GitHub Issues: [Create an issue]
- Email: dev@insightlabs.io
- Slack: #insighta-support

---

**Built with ❤️ for Insighta Labs+**
