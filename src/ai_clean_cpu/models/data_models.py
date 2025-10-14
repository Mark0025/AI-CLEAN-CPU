"""
Pydantic models for type safety and validation.
"""

from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field, validator


class SpaceItem(BaseModel):
    """Represents a file or directory with size information."""

    path: Path = Field(..., description="Path to the file or directory")
    size: int = Field(..., ge=0, description="Size in bytes")
    is_file: bool = Field(..., description="True if file, False if directory")
    modified_time: datetime | None = Field(None, description="Last modified time")

    @validator("path")
    def path_must_exist(cls, v: Path) -> Path:
        """Ensure path exists."""
        if not v.exists():
            raise ValueError(f"Path does not exist: {v}")
        return v

    @property
    def size_human(self) -> str:
        """Human readable size."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if self.size < 1024.0:
                return f"{self.size:.1f} {unit}"
            self.size /= 1024.0
        return f"{self.size:.1f} PB"


class AnalysisResult(BaseModel):
    """Result of disk analysis."""

    total_size: int = Field(..., ge=0, description="Total size analyzed")
    item_count: int = Field(..., ge=0, description="Total number of items")
    categories: dict[str, list[SpaceItem]] = Field(default_factory=dict)
    analysis_time: datetime = Field(default_factory=datetime.now)
    errors: list[str] = Field(default_factory=list)

    @property
    def total_size_human(self) -> str:
        """Human readable total size."""
        size = self.total_size
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"


class CleanupConfig(BaseModel):
    """Configuration for cleanup operations."""

    max_workers: int = Field(
        default=6, ge=1, le=20, description="Max concurrent workers"
    )
    dry_run: bool = Field(default=True, description="Don't actually delete files")
    protect_ai_files: bool = Field(
        default=True, description="Protect AI conversation files"
    )
    max_file_size: int = Field(
        default=1024**3, ge=0, description="Max file size to process (bytes)"
    )
    exclude_patterns: list[str] = Field(
        default_factory=list, description="Patterns to exclude"
    )

    @validator("exclude_patterns")
    def validate_patterns(cls, v: list[str]) -> list[str]:
        """Validate exclude patterns."""
        # Add common AI file patterns
        ai_patterns = [".claude", ".cursor", ".warp", ".copilot"]
        for pattern in ai_patterns:
            if pattern not in v:
                v.append(pattern)
        return v


class ProgressUpdate(BaseModel):
    """Progress update for long-running operations."""

    current_task: str = Field(..., description="Current task description")
    progress: float = Field(
        ..., ge=0.0, le=1.0, description="Progress as fraction (0-1)"
    )
    items_processed: int = Field(..., ge=0, description="Number of items processed")
    total_items: int | None = Field(None, ge=0, description="Total items to process")
    estimated_time_remaining: float | None = Field(
        None, ge=0, description="Estimated seconds remaining"
    )

    @property
    def progress_percent(self) -> str:
        """Progress as percentage string."""
        return f"{self.progress * 100:.1f}%"
