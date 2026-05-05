.PHONY: help install install-dev clean lint format test build docs

help:
	@echo "Insighta CLI - Development Tasks"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Available targets:"
	@echo "  install        Install the CLI"
	@echo "  install-dev    Install with development dependencies"
	@echo "  clean          Remove build artifacts"
	@echo "  lint           Run linting checks (ruff + black check)"
	@echo "  format         Format code with black"
	@echo "  test           Run test suite"
	@echo "  test-cov       Run tests with coverage report"
	@echo "  build          Build distribution packages"
	@echo "  help           Show this help message"

install:
	pip install .

install-dev:
	pip install -e ".[dev]"

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

lint:
	ruff check insighta_cli/
	black --check insighta_cli/

format:
	black insighta_cli/
	ruff check --fix insighta_cli/

test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=insighta_cli --cov-report=html --cov-report=term-missing

build: clean
	python -m build

develop:
	pip install -e ".[dev]"
	pre-commit install

verify: lint test
	@echo "✓ All checks passed!"

.DEFAULT_GOAL := help
