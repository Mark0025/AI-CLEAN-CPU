"""Test suite for checking application readiness."""

import importlib
import os
from pathlib import Path


def test_required_files_exist():
    """Verify all required files are present."""
    base_dir = Path(__file__).parent.parent  # Go up one directory from tests
    required_files = [
        "src/ai_clean_cpu/core/analyzer/analyzer.py",
        "src/ai_clean_cpu/core/constants.py",
        "src/ai_clean_cpu/utils/ai_safety.py",
        "src/ai_clean_cpu/utils/logging_utils.py",
        "src/ai_clean_cpu/utils/progress.py",
        "src/ai_clean_cpu/adapters/base.py",
        "src/ai_clean_cpu/adapters/strategies.py",
        "pyproject.toml",
        "main.py",
    ]

    missing_files = []
    for file in required_files:
        if not (base_dir / file).exists():
            missing_files.append(file)

    assert not missing_files, f"Missing required files: {missing_files}"


def test_environment_setup():
    """Check environment configuration."""
    assert (
        "OPENAI_API_KEY" in os.environ or Path(".env").exists()
    ), "OpenAI API key not configured"


def test_dependencies_installed():
    """Verify all required dependencies are installed."""
    required_packages = [
        "openai",
        "dotenv",  # python-dotenv installs as 'dotenv'
        "colorama",
        "pytest",
        "pytest_asyncio",  # pytest-asyncio installs as 'pytest_asyncio'
        "pytest_cov",  # pytest-cov installs as 'pytest_cov'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            importlib.import_module(package)
        except ImportError:
            missing_packages.append(package)

    assert not missing_packages, f"Missing required packages: {missing_packages}"
