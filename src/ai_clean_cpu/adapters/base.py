"""Base strategy classes for directory operations."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class DirectoryStrategy(ABC):
    """Abstract base class for directory cleanup strategies."""

    def __init__(self, target_path: Path):
        self.target_path = target_path

    @abstractmethod
    def execute(self, source_path: Path) -> dict[str, Any]:
        """Execute the strategy on the source path."""
        pass

    @abstractmethod
    def can_handle(self, path: Path) -> bool:
        """Check if this strategy can handle the given path."""
        pass


class MoveStrategy(DirectoryStrategy):
    """Strategy for moving directories."""

    def __init__(self, target_path: Path, ai_safety=None):
        """Initialize with target path and optional AI safety checker."""
        super().__init__(target_path)
        self.ai_safety = ai_safety

    def execute(self, source_path: Path) -> dict[str, Any]:
        """Move the source to target."""
        try:
            import shutil

            target = self.target_path / source_path.name
            shutil.move(str(source_path), str(target))
            return {"success": True, "moved_to": str(target)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def can_handle(self, path: Path) -> bool:
        """Can handle any directory."""
        return path.is_dir()


class DeleteStrategy(DirectoryStrategy):
    """Strategy for deleting directories."""

    def execute(self, source_path: Path) -> dict[str, Any]:
        """Delete the source path."""
        try:
            import shutil

            if source_path.is_dir():
                shutil.rmtree(source_path)
            else:
                source_path.unlink()
            return {"success": True, "deleted": str(source_path)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def can_handle(self, path: Path) -> bool:
        """Can handle any path."""
        return True
