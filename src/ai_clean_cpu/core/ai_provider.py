"""AI provider abstraction for different AI services."""

import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    async def analyze_text(self, text: str) -> dict[str, Any]:
        """Analyze text using AI."""
        pass

    @abstractmethod
    async def is_safe_to_delete(self, file_path: str) -> bool:
        """Check if a file is safe to delete."""
        pass


class MockAIProvider(AIProvider):
    """Mock AI provider for testing."""

    async def analyze_text(self, text: str) -> dict[str, Any]:
        """Mock text analysis."""
        return {"analysis": "mock", "confidence": 0.8}

    async def is_safe_to_delete(self, file_path: str) -> bool:
        """Mock safety check - always returns True for testing."""
        return True


# Default provider instance
ai_provider = MockAIProvider()
