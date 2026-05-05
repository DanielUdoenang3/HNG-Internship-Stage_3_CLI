# Quick Start Guide

## Installation

### From PyPI (when published)
```bash
pip install insighta-cli
```

### From Source
```bash
git clone <repository>
cd cli
pip install -e .
```

## First Steps

### 1. Verify Installation
```bash
insighta version
```

### 2. Setup Environment (Optional)
```bash
# Copy environment template
cp .env.example .env

# Edit if needed (for non-standard backend URL)
nano .env
```

### 3. Login to GitHub
```bash
insighta login
```

This will:
- Open your default browser to GitHub OAuth
- Ask for permission to access basic profile info
- Redirect back to CLI and store credentials locally

### 4. Check Who You Are
```bash
insighta whoami
```

### 5. Explore Profiles
```bash
# List first 10 profiles
insighta profiles list

# See a specific profile
insighta profiles get <profile-id>

# Search with natural language
insighta profiles search "engineers from San Francisco"

# Export to CSV
insighta profiles export --format csv
```

### 6. Manage Your Session
```bash
# Logout when done
insighta logout
```

## Common Commands

### Profile Discovery
```bash
# All profiles
insighta profiles list

# With pagination
insighta profiles list --page 2 --limit 20

# Filter by attributes
insighta profiles list --country NG --gender male --age-group adult

# Sort results
insighta profiles list --sort-by age --order desc

# Combine filters
insighta profiles list --country US --min-age 25 --max-age 35
```

### Searching
```bash
# Simple search
insighta profiles search "john"

# Advanced search
insighta profiles search "males aged 25-35 from Nigeria"
```

### Export
```bash
# All profiles
insighta profiles export --format csv

# With filters
insighta profiles export --format csv --country NG --gender female
```

### Admin-Only
```bash
# Create profile (requires admin role)
insighta profiles create --name "John Doe"
```

## Environment Variables

Configure via `.env` file:

```bash
# Backend API URL
BACKEND_URL=http://localhost:8000

# GitHub OAuth Client ID (backend only)
GITHUB_CLIENT_ID=your_client_id

# CLI Callback Configuration
CLI_CALLBACK_HOST=127.0.0.1
CLI_CALLBACK_PORT=8888
```

## Credential Storage

Your credentials are stored at: `~/.insighta/credentials.json`

Structure:
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "user_info": {
    "username": "...",
    "email": "...",
    "role": "analyst"
  }
}
```

⚠️ **Never share your credentials file!**

## Troubleshooting

### Installation Issues
```bash
# Reinstall
pip install --force-reinstall -e .

# Check installation
pip show insighta-cli
which insighta
```

### Command Not Found
```bash
# Reinstall
pip install -e .

# Or add to PATH
export PATH="$PATH:~/.local/bin"
```

### Authentication Issues
```bash
# Clear credentials
insighta logout

# Try again
insighta login
```

### API Connection Issues
```bash
# Check backend is running
curl http://localhost:8000/health

# Update backend URL if needed
export BACKEND_URL=https://api.insightlabs.io
```

## Getting Help

```bash
# General help
insighta --help

# Command help
insighta profiles --help
insighta profiles list --help

# Authentication help
insighta auth --help
insighta auth login --help
```

## Next Steps

- Read [README.md](README.md) for comprehensive documentation
- Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- Review examples in documentation
- Join our community Slack

## Support

- 📧 Email: dev@insightlabs.io
- 🐛 Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions
- 📚 Docs: README.md
