# Contributing to Insighta CLI

Thank you for your interest in contributing to Insighta CLI! We appreciate your efforts to improve our project.

## Code of Conduct

Please be respectful and constructive in all interactions with the community.

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git
- pip

### Development Setup

1. **Fork the repository**
   ```bash
   git clone https://github.com/your-username/insighta-cli.git
   cd insighta-cli
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install development dependencies**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Create a feature branch**
   ```bash
   git checkout -b feat/your-feature-name
   ```

## Development Guidelines

### Code Style

We follow PEP 8 with the following tools:

- **Black** for code formatting
- **Ruff** for linting
- **Type hints** for type safety

Format your code before committing:

```bash
black insighta_cli/
ruff check insighta_cli/
```

### Commit Messages

Use conventional commits format:

```
feat(scope): brief description
fix(scope): brief description
docs(scope): brief description
test(scope): brief description
refactor(scope): brief description
chore(scope): brief description
```

Examples:
```
feat(auth): add PKCE flow support
fix(cli): handle token refresh timeout
docs(readme): update authentication section
test(api): add test for profile export
```

### Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feat/your-feature
   ```

2. **Make your changes** and test thoroughly

3. **Run linting and tests**
   ```bash
   black insighta_cli/
   ruff check insighta_cli/
   pytest tests/
   ```

4. **Commit with conventional format**
   ```bash
   git commit -m "feat(scope): description"
   ```

5. **Push to your fork**
   ```bash
   git push origin feat/your-feature
   ```

6. **Open a Pull Request** with:
   - Clear title describing the change
   - Description of what changed and why
   - Reference to any related issues
   - Screenshots/examples if applicable

### Testing

All code should include appropriate tests:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=insighta_cli

# Run specific test file
pytest tests/test_auth.py

# Run specific test
pytest tests/test_auth.py::TestOAuthFlow::test_authenticate
```

Aim for >80% code coverage.

## Areas for Contribution

### High Priority
- [ ] Enhanced error messages and user guidance
- [ ] Support for additional OAuth providers
- [ ] Performance optimizations
- [ ] Documentation improvements

### Medium Priority
- [ ] Additional profile filters
- [ ] Export format options (JSON, Excel)
- [ ] Shell completion scripts
- [ ] Configuration profiles

### Low Priority
- [ ] UI themes and colors
- [ ] Custom table formatting
- [ ] Output caching

## Development Workflow

### Local Testing

```bash
# Install in editable mode
pip install -e .

# Test command
insighta --help

# Test with local backend
export BACKEND_URL=http://localhost:8000
insighta login
```

### Common Tasks

**Run full CI suite locally:**
```bash
black insighta_cli/
ruff check insighta_cli/
pytest --cov=insighta_cli tests/
```

**Debug authentication flow:**
```bash
# Enable verbose output
INSIGHTA_DEBUG=1 insighta login
```

**Check dependencies:**
```bash
pip check
pip outdated
```

## Reporting Issues

When reporting issues, please include:

1. **Python version**
   ```bash
   python --version
   ```

2. **CLI version**
   ```bash
   insighta version
   ```

3. **Operating system**

4. **Detailed description** of the problem

5. **Steps to reproduce**

6. **Expected behavior**

7. **Actual behavior**

8. **Error message** (if any)

Example:
```
## Python Version
3.11.0

## CLI Version
1.0.0

## Operating System
macOS 14.0

## Description
Login command hangs after GitHub authentication

## Steps to Reproduce
1. Run `insighta login`
2. Complete GitHub authentication in browser
3. Wait for callback

## Expected Behavior
CLI shows success message and stores credentials

## Actual Behavior
CLI hangs indefinitely

## Error Message
None
```

## Questions?

- Check the [README](README.md) for documentation
- Review [existing issues](https://github.com/insightlabs/cli/issues)
- Open a [discussion](https://github.com/insightlabs/cli/discussions)
- Email us at dev@insightlabs.io

## License

By contributing to Insighta CLI, you agree that your contributions will be licensed under its MIT License.

---

Thank you for contributing to making Insighta CLI better! 🚀
