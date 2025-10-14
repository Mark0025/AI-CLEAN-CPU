"""Test environment setup to avoid API key requirements."""

import os

import pytest


@pytest.fixture(autouse=True)
def mock_environment():
    """Mock environment variables for testing."""
    # Mock API keys to avoid real API calls
    os.environ["OPENROUTER_API_KEY"] = "test-key"
    os.environ["RUNPOD_API_KEY"] = "test-key"
    os.environ["OPENAI_API_KEY"] = "test-key"

    yield

    # Clean up after test
    for key in ["OPENROUTER_API_KEY", "RUNPOD_API_KEY", "OPENAI_API_KEY"]:
        os.environ.pop(key, None)
