"""Progress-aware disk analyzer with real-time monitoring."""

import asyncio
from datetime import datetime
from pathlib import Path

from ai_clean_cpu.core.analyzer.disk_analyzer import DiskSpaceAnalyzer
from ai_clean_cpu.models.data_models import SpaceItem
from ai_clean_cpu.utils.logging.progress_logger import progress_logger


class ProgressAwareDiskAnalyzer(DiskSpaceAnalyzer):
    """Disk analyzer with real-time progress monitoring."""

    def __init__(self, max_workers: int = 6, max_depth: int = None):
        super().__init__(max_workers, max_depth)
        self.progress_logger = progress_logger
        self.scanned_directories = 0
        self.total_directories = 0
        self.current_operation = ""

    def start_progress_monitoring(
        self, operation: str = "Analysis", total_items: int = 0
    ):
        """Start progress monitoring."""
        self.progress_logger.start_progress_monitoring(operation, total_items)

    def stop_progress_monitoring(self, success: bool = True):
        """Stop progress monitoring."""
        self.progress_logger.stop_progress_monitoring(success)

    async def analyze_system_wide_with_progress(
        self, root_directory: Path = Path("/")
    ) -> dict[str, list[SpaceItem]]:
        """Analyze entire system with progress monitoring."""
        self.progress_logger.start_progress_monitoring("System Analysis", 0)

        try:
            # Get all directories to analyze
            directories_to_scan = []

            if root_directory == Path("/"):
                # User-only scan - focus on safe user areas only
                home_dir = Path.home()
                directories_to_scan.extend(
                    [
                        home_dir,
                        home_dir / "Downloads",
                        home_dir / "Desktop",
                        home_dir / "Documents",
                        home_dir / "Pictures",
                        home_dir / "Movies",
                        home_dir / "Music",
                        home_dir
                        / "Library"
                        / "Caches",  # Only caches, not entire Library
                        home_dir / "Library" / "Logs",  # Only logs, not entire Library
                        home_dir / "Applications",  # User applications only
                        Path("/tmp"),  # Only system temp, not /var/tmp or /private/tmp
                    ]
                )
            else:
                # Single directory scan
                directories_to_scan = [root_directory]

            # Filter out non-existent directories
            directories_to_scan = [
                d for d in directories_to_scan if d.exists() and d.is_dir()
            ]

            self.total_directories = len(directories_to_scan)
            self.scanned_directories = 0

            self.progress_logger.update_progress(0, "Initializing", "starting")

            # Analyze each directory with progress updates
            combined_results = {}

            for _i, directory in enumerate(directories_to_scan):
                if self._should_skip_directory(directory):
                    self.progress_logger.log_info(
                        f"Skipping system directory: {directory}"
                    )
                    continue

                # Update progress
                self.progress_logger.update_progress(0, str(directory), "analyzing")

                try:
                    # Analyze this directory
                    result = await self.analyze_directory_with_progress(directory)

                    # Combine results
                    for category, items in result.items():
                        if category not in combined_results:
                            combined_results[category] = []
                        combined_results[category].extend(items)

                    self.scanned_directories += 1
                    self.progress_logger.update_progress(1, str(directory), "completed")

                except Exception as e:
                    self.progress_logger.log_error(f"Error analyzing {directory}: {e}")
                    continue

            # Sort by size (largest first)
            for category in combined_results:
                combined_results[category].sort(key=lambda x: x.size, reverse=True)

            total_items = sum(len(items) for items in combined_results.values())
            total_size = sum(
                item.size for items in combined_results.values() for item in items
            )

            self.progress_logger.log_analysis_complete(
                total_items, self._format_size(total_size)
            )
            self.progress_logger.stop_progress_monitoring(success=True)

            return combined_results

        except Exception as e:
            self.progress_logger.log_error(f"System analysis failed: {e}")
            self.progress_logger.stop_progress_monitoring(success=False)
            raise

    async def analyze_directory_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        """Analyze directory with progress monitoring."""
        self.progress_logger.log_directory_scan(str(directory))

        # Check if we should skip this directory
        if self._should_skip_directory(directory):
            self.progress_logger.log_info(f"Skipping system directory: {directory}")
            return {}

        # Run analysis in parallel with progress updates
        tasks = [
            self._find_cache_files_with_progress(directory),
            self._find_log_files_with_progress(directory),
            self._find_temp_files_with_progress(directory),
            self._find_build_artifacts_with_progress(directory),
            self._find_dependencies_with_progress(directory),
            self._find_media_files_with_progress(directory),
            self._find_safe_patterns_with_progress(directory),
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Combine results by category
        categorized = {}
        for category_results in results:
            if isinstance(category_results, Exception):
                self.progress_logger.log_error(f"Error in analysis: {category_results}")
                continue

            for category, items in category_results.items():
                if category not in categorized:
                    categorized[category] = []
                categorized[category].extend(items)

        # Sort by size (largest first)
        for category in categorized:
            categorized[category].sort(key=lambda x: x.size, reverse=True)

        total_items = sum(len(items) for items in categorized.values())
        total_size = sum(item.size for items in categorized.values() for item in items)

        self.progress_logger.log_analysis_complete(
            total_items, self._format_size(total_size)
        )

        return categorized

    async def _find_by_category_with_progress(
        self, directory: Path, category: str
    ) -> dict[str, list[SpaceItem]]:
        """Find files by category with progress monitoring."""
        items = []
        config = self.category_patterns[category]

        try:
            # Check patterns
            for pattern in config["patterns"]:
                try:
                    pattern_items = []
                    for path in directory.glob(pattern):
                        if path.exists():
                            # PROTECT AI conversation files
                            if self._is_ai_conversation_file(path):
                                self.progress_logger.log_ai_protection(str(path))
                                continue

                            size = await self._get_size_async(path)
                            if size > 0:
                                pattern_items.append(
                                    SpaceItem(
                                        path=path,
                                        size=size,
                                        is_file=path.is_file(),
                                        modified_time=datetime.fromtimestamp(
                                            path.stat().st_mtime
                                        ),
                                    )
                                )

                    items.extend(pattern_items)
                    self.progress_logger.update_progress(
                        len(pattern_items), str(directory), f"scanning {category}"
                    )

                except KeyboardInterrupt:
                    self.progress_logger.log_warning(
                        f"Analysis interrupted by user in pattern {pattern}"
                    )
                    raise
                except Exception as e:
                    self.progress_logger.log_error(
                        f"Error processing pattern {pattern}: {e}"
                    )

            # Check extensions
            for ext in config["extensions"]:
                try:
                    ext_items = []
                    for path in directory.rglob(f"*{ext}"):
                        if path.exists():
                            # PROTECT AI conversation files
                            if self._is_ai_conversation_file(path):
                                self.progress_logger.log_ai_protection(str(path))
                                continue

                            size = await self._get_size_async(path)
                            if size > 0:
                                ext_items.append(
                                    SpaceItem(
                                        path=path,
                                        size=size,
                                        is_file=True,
                                        modified_time=datetime.fromtimestamp(
                                            path.stat().st_mtime
                                        ),
                                    )
                                )

                    items.extend(ext_items)
                    self.progress_logger.update_progress(
                        len(ext_items), str(directory), f"scanning {category}"
                    )

                except KeyboardInterrupt:
                    self.progress_logger.log_warning(
                        f"Analysis interrupted by user in extension {ext}"
                    )
                    raise
                except Exception as e:
                    self.progress_logger.log_error(
                        f"Error processing extension {ext}: {e}"
                    )

        except KeyboardInterrupt:
            self.progress_logger.log_warning(
                f"Analysis interrupted by user in category {category}"
            )
            raise

        return {category: items}

    # Create progress-aware versions of all find methods
    async def _find_cache_files_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "cache")

    async def _find_log_files_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "logs")

    async def _find_temp_files_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "temp")

    async def _find_build_artifacts_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "build")

    async def _find_dependencies_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "deps")

    async def _find_media_files_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "media")

    async def _find_safe_patterns_with_progress(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        return await self._find_by_category_with_progress(directory, "safe_patterns")
