# AI Cleanup Assistant - Development Commands

.PHONY: help fmt lint type test clean install dev

help:  ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	uv sync

dev:  ## Install development dependencies
	uv add --dev pre-commit pytest pytest-asyncio pytest-cov

fmt:  ## Format code with Black
	black .

lint:  ## Lint code with Ruff
	ruff check . --fix

type:  ## Type check with MyPy
	mypy .

test:  ## Run tests
	pytest

clean:  ## Clean up temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .mypy_cache

check: fmt lint type  ## Run all checks (format, lint, type)

pre-commit-install:  ## Install pre-commit hooks
	pre-commit install

pre-commit-run:  ## Run pre-commit on all files
	pre-commit run --all-files

run:  ## Run the application
	uv run python main.py

cli:  ## Run CLI help
	uv run python src/core/interface/cli.py --help

tree:  ## Generate tree documentation
	uv run python scripts/generate_tree.py

# Development workflow
all: clean install dev pre-commit-install check  ## Full setup for development
