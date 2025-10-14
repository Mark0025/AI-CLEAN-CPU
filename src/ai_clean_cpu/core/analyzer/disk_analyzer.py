"""Async disk space analyzer for identifying space wasters."""

import asyncio
import logging
import shutil
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from ai_clean_cpu.models.data_models import SpaceItem


class DiskSpaceAnalyzer:
    """Async disk space analyzer for finding space wasters."""

    def __init__(self, max_workers: int = 10, max_depth: int = None):
        self.logger = logging.getLogger(__name__)
        self.max_workers = max_workers
        self.max_depth = max_depth
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

        # System directories to skip for safety
        self.skip_directories = {
            "/System",
            "/Library",
            "/usr",
            "/bin",
            "/sbin",
            "/etc",
            "/var",
            "/private/var",
            "/private/etc",
            "/private/tmp",
            "/Applications",
            "/System/Library",
            "/usr/lib",
            "/usr/bin",
            "/usr/sbin",
            "/usr/share",
            "/usr/local",
            "/opt",
        }

        # AI conversation directories to protect
        self.protected_ai_directories = {
            ".claude",
            ".cursor",
            ".warp",
            ".copilot",
            ".github-copilot",
            ".vscode",
            ".cursor-tutor",
            ".ai-assistant",
            ".chatgpt",
            ".openai",
            ".anthropic",
            ".perplexity",
            ".bard",
            ".gemini",
        }

        # AI conversation file patterns to protect
        self.protected_ai_patterns = {
            "**/.claude/**",
            "**/.cursor/**",
            "**/.warp/**",
            "**/.copilot/**",
            "**/.github-copilot/**",
            "**/.vscode/**",
            "**/.cursor-tutor/**",
            "**/.ai-assistant/**",
            "**/.chatgpt/**",
            "**/.openai/**",
            "**/.anthropic/**",
            "**/.perplexity/**",
            "**/.bard/**",
            "**/.gemini/**",
            "**/conversations/**",
            "**/chat_history/**",
            "**/ai_logs/**",
            "**/claude_logs/**",
            "**/cursor_logs/**",
            "**/warp_logs/**",
        }

        # User directories to prioritize
        self.user_directories = {
            "Downloads",
            "Desktop",
            "Documents",
            "Pictures",
            "Movies",
            "Music",
            "Library",
            "Applications",
            "Public",
            "Dropbox",
            "Google Drive",
            "OneDrive",
            "iCloud Drive",
        }

        # Define patterns for different categories
        self.category_patterns = {
            "cache": {
                "patterns": [
                    "**/cache/**",
                    "**/.cache/**",
                    "**/tmp/**",
                    "**/.tmp/**",
                    "**/node_modules/.cache/**",
                    "**/__pycache__/**",
                    "**/.pytest_cache/**",
                    "**/dist/**",
                    "**/build/**",
                    "**/.next/**",
                    "**/.nuxt/**",
                    "**/target/**",
                ],
                "extensions": [".cache", ".tmp", ".temp"],
                "safety": "safe",
            },
            "logs": {
                "patterns": ["**/*.log", "**/logs/**", "**/log/**"],
                "extensions": [".log", ".logs"],
                "safety": "safe",
            },
            "temp": {
                "patterns": [
                    "**/temp/**",
                    "**/tmp/**",
                    "**/temporary/**",
                    "**/Temporary Items/**",
                    "**/.Trash/**",
                ],
                "extensions": [".tmp", ".temp", ".bak", ".backup"],
                "safety": "safe",
            },
            "build": {
                "patterns": [
                    "**/build/**",
                    "**/dist/**",
                    "**/out/**",
                    "**/target/**",
                    "**/bin/**",
                    "**/obj/**",
                    "**/.gradle/**",
                ],
                "extensions": [".o", ".obj", ".exe", ".dll", ".so"],
                "safety": "caution",
            },
            "deps": {
                "patterns": [
                    "**/node_modules/**",
                    "**/venv/**",
                    "**/.venv/**",
                    "**/env/**",
                    "**/.env/**",
                    "**/vendor/**",
                    "**/packages/**",
                    "**/bower_components/**",
                ],
                "extensions": [],
                "safety": "caution",
            },
            "media": {
                "patterns": ["**/Downloads/**", "**/downloads/**"],
                "extensions": [
                    ".mp4",
                    ".avi",
                    ".mkv",
                    ".mov",
                    ".wmv",
                    ".flv",
                    ".mp3",
                    ".wav",
                    ".flac",
                    ".aac",
                    ".jpg",
                    ".jpeg",
                    ".png",
                    ".gif",
                    ".bmp",
                    ".tiff",
                    ".raw",
                ],
                "safety": "caution",
            },
        }

        # Known safe-to-delete patterns
        self.safe_patterns = {
            "**/.DS_Store",
            "**/Thumbs.db",
            "**/desktop.ini",
            "**/.Spotlight-V100/**",
            "**/.Trashes/**",
            "**/.fseventsd/**",
            "**/.VolumeIcon.icns",
            "**/.apdisk",
            "**/.localized",
            "**/Icon?",
            "**/._*",
            "**/.AppleDouble/**",
        }

    def _should_skip_directory(self, path: Path) -> bool:
        """Check if directory should be skipped for safety."""
        path_str = str(path)

        # Skip system directories
        for skip_dir in self.skip_directories:
            if path_str.startswith(skip_dir):
                return True

        # PROTECT AI conversation directories
        for protected_dir in self.protected_ai_directories:
            if path.name == protected_dir or path_str.endswith(f"/{protected_dir}"):
                self.logger.info(f"🛡️  Protecting AI conversation directory: {path}")
                return True

        # Skip hidden system directories (but allow AI conversation dirs)
        if path.name.startswith(".") and path.name not in [
            ".cache",
            ".tmp",
            ".temp",
        ] + list(self.protected_ai_directories):
            return True

        # Skip if max depth exceeded
        if self.max_depth is not None:
            depth = len(path.parts) - len(Path.cwd().parts)
            if depth > self.max_depth:
                return True

        return False

    def _is_user_directory(self, path: Path) -> bool:
        """Check if directory is a user directory (higher priority)."""
        return path.name in self.user_directories

    def _is_ai_conversation_file(self, path: Path) -> bool:
        """Check if file is an AI conversation file that should be protected."""
        str(path)

        # Check if path matches protected AI patterns
        for pattern in self.protected_ai_patterns:
            if path.match(pattern):
                return True

        # Check if file is in a protected AI directory
        for part in path.parts:
            if part in self.protected_ai_directories:
                return True

        # Check for AI conversation file extensions/names
        ai_file_patterns = [
            "conversation",
            "chat_history",
            "ai_log",
            "claude_log",
            "cursor_log",
            "warp_log",
            "copilot_log",
            "assistant_log",
            "warp_chat",
            "cursor_chat",
            "claude_chat",
            "ai_chat",
        ]

        file_name_lower = path.name.lower()
        return any(pattern in file_name_lower for pattern in ai_file_patterns)

    async def analyze_directory(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Analyze directory for space wasters."""
        self.logger.info(f"Starting disk space analysis of {directory}")

        # Check if we should skip this directory
        if self._should_skip_directory(directory):
            self.logger.info(f"Skipping system directory: {directory}")
            return {}

        # Run analysis in parallel
        tasks = [
            self._find_cache_files(directory),
            self._find_log_files(directory),
            self._find_temp_files(directory),
            self._find_build_artifacts(directory),
            self._find_dependencies(directory),
            self._find_media_files(directory),
            self._find_safe_patterns(directory),
        ]

        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
        except KeyboardInterrupt:
            self.logger.info("Analysis cancelled by user")
            # Cancel all tasks
            for task in tasks:
                if hasattr(task, "cancel"):
                    task.cancel()
            raise

        # Combine results by category
        categorized = {}
        for category_results in results:
            for category, items in category_results.items():
                if category not in categorized:
                    categorized[category] = []
                categorized[category].extend(items)

        # Sort by size (largest first)
        for category in categorized:
            categorized[category].sort(key=lambda x: x.size, reverse=True)

        total_items = sum(len(items) for items in categorized.values())
        total_size = sum(item.size for items in categorized.values() for item in items)

        self.logger.info(
            f"Analysis complete: {total_items} items, {self._format_size(total_size)} total"
        )

        return categorized

    async def analyze_system_wide(
        self, root_directory: Path = Path("/")
    ) -> dict[str, list[SpaceItem]]:
        """Analyze user directories for space wasters (safe areas only)."""
        self.logger.info(f"Starting user directory analysis from {root_directory}")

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

            self.logger.info(f"Scanning {len(directories_to_scan)} directories")

            # Analyze each directory in parallel
            tasks = []
            for directory in directories_to_scan:
                if not self._should_skip_directory(directory):
                    tasks.append(self.analyze_directory(directory))

            if not tasks:
                self.logger.warning("No directories to scan")
                return {}

            # Run all analyses in parallel with proper exception handling
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Combine results
            combined_results = {}
            for result in results:
                if isinstance(result, Exception):
                    if isinstance(result, KeyboardInterrupt):
                        self.logger.info("System-wide analysis interrupted by user")
                        raise
                    self.logger.error(f"Error in analysis: {result}")
                    continue

                for category, items in result.items():
                    if category not in combined_results:
                        combined_results[category] = []
                    combined_results[category].extend(items)

            # Sort by size (largest first)
            for category in combined_results:
                combined_results[category].sort(key=lambda x: x.size, reverse=True)

            total_items = sum(len(items) for items in combined_results.values())
            total_size = sum(
                item.size for items in combined_results.values() for item in items
            )

            self.logger.info(
                f"User directory analysis complete: {total_items} items, {self._format_size(total_size)} total"
            )

            return combined_results

        except KeyboardInterrupt:
            self.logger.info("User directory analysis interrupted by user")
            raise
        except Exception as e:
            self.logger.error(f"Error in user directory analysis: {e}")
            raise

    async def _find_cache_files(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Find cache files and directories."""
        return await self._find_by_category(directory, "cache")

    async def _find_log_files(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Find log files (excluding AI conversation logs)."""
        return await self._find_by_category(directory, "logs")

    async def _find_temp_files(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Find temporary files."""
        return await self._find_by_category(directory, "temp")

    async def _find_build_artifacts(
        self, directory: Path
    ) -> dict[str, list[SpaceItem]]:
        """Find build artifacts."""
        return await self._find_by_category(directory, "build")

    async def _find_dependencies(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Find dependency directories."""
        return await self._find_by_category(directory, "deps")

    async def _find_media_files(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Find large media files."""
        return await self._find_by_category(directory, "media")

    async def _find_safe_patterns(self, directory: Path) -> dict[str, list[SpaceItem]]:
        """Find files matching safe-to-delete patterns."""
        items = []

        try:
            for pattern in self.safe_patterns:
                try:
                    for path in directory.glob(pattern):
                        if path.exists():
                            # PROTECT AI conversation files
                            if self._is_ai_conversation_file(path):
                                self.logger.info(
                                    f"🛡️  Protecting AI conversation file: {path}"
                                )
                                continue

                            size = await self._get_size_async(path)
                            if size > 0:
                                items.append(
                                    SpaceItem(
                                        path=path,
                                        size=size,
                                        type="file" if path.is_file() else "directory",
                                        category="safe_patterns",
                                        safety_level="safe",
                                        last_modified=datetime.fromtimestamp(
                                            path.stat().st_mtime
                                        ),
                                        description=f"System file matching safe pattern: {pattern}",
                                        estimated_savings=size,
                                    )
                                )
                except KeyboardInterrupt:
                    self.logger.info(
                        f"Analysis interrupted by user in safe pattern {pattern}"
                    )
                    raise
                except Exception as e:
                    self.logger.debug(f"Error processing pattern {pattern}: {e}")
        except KeyboardInterrupt:
            self.logger.info("Analysis interrupted by user in safe patterns")
            raise

        return {"safe_patterns": items}

    async def _find_by_category(
        self, directory: Path, category: str
    ) -> dict[str, list[SpaceItem]]:
        """Find files by category using patterns and extensions."""
        items = []
        config = self.category_patterns[category]

        try:
            # Check patterns
            for pattern in config["patterns"]:
                try:
                    for path in directory.glob(pattern):
                        if path.exists():
                            # PROTECT AI conversation files
                            if self._is_ai_conversation_file(path):
                                self.logger.info(
                                    f"🛡️  Protecting AI conversation file: {path}"
                                )
                                continue

                            size = await self._get_size_async(path)
                            if size > 0:
                                items.append(
                                    SpaceItem(
                                        path=path,
                                        size=size,
                                        type="file" if path.is_file() else "directory",
                                        category=category,
                                        safety_level=config["safety"],
                                        last_modified=datetime.fromtimestamp(
                                            path.stat().st_mtime
                                        ),
                                        description=self._get_description(
                                            path, category
                                        ),
                                        estimated_savings=size,
                                    )
                                )
                except KeyboardInterrupt:
                    self.logger.info(
                        f"Analysis interrupted by user in pattern {pattern}"
                    )
                    raise
                except Exception as e:
                    self.logger.debug(f"Error processing pattern {pattern}: {e}")

            # Check extensions
            for ext in config["extensions"]:
                try:
                    for path in directory.rglob(f"*{ext}"):
                        if path.exists():
                            # PROTECT AI conversation files
                            if self._is_ai_conversation_file(path):
                                self.logger.info(
                                    f"🛡️  Protecting AI conversation file: {path}"
                                )
                                continue

                            size = await self._get_size_async(path)
                            if size > 0:
                                items.append(
                                    SpaceItem(
                                        path=path,
                                        size=size,
                                        type="file",
                                        category=category,
                                        safety_level=config["safety"],
                                        last_modified=datetime.fromtimestamp(
                                            path.stat().st_mtime
                                        ),
                                        description=self._get_description(
                                            path, category
                                        ),
                                        estimated_savings=size,
                                    )
                                )
                except KeyboardInterrupt:
                    self.logger.info(f"Analysis interrupted by user in extension {ext}")
                    raise
                except Exception as e:
                    self.logger.debug(f"Error processing extension {ext}: {e}")

        except KeyboardInterrupt:
            self.logger.info(f"Analysis interrupted by user in category {category}")
            raise

        return {category: items}

    async def _get_size_async(self, path: Path) -> int:
        """Get size of file or directory asynchronously."""
        try:
            if path.is_file():
                return path.stat().st_size
            elif path.is_dir():
                # Use thread pool for directory size calculation
                loop = asyncio.get_event_loop()
                return await loop.run_in_executor(
                    self.executor, self._get_dir_size, path
                )
            return 0
        except (OSError, PermissionError):
            return 0

    def _get_dir_size(self, path: Path) -> int:
        """Calculate directory size (runs in thread pool)."""
        total = 0
        try:
            for item in path.rglob("*"):
                if item.is_file():
                    try:
                        total += item.stat().st_size
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        return total

    def _get_description(self, path: Path, category: str) -> str:
        """Get human-readable description for a path."""
        descriptions = {
            "cache": "Cache files that can be safely deleted",
            "logs": "Log files that can be safely deleted",
            "temp": "Temporary files that can be safely deleted",
            "build": "Build artifacts (check if rebuildable)",
            "deps": "Dependencies (can be reinstalled)",
            "media": "Media files (check if needed)",
            "safe_patterns": "System files safe to delete",
        }

        base_desc = descriptions.get(category, "File or directory")

        if path.is_dir():
            return f"{base_desc} (directory)"
        else:
            ext = path.suffix.lower()
            if ext in [".log"]:
                return f"{base_desc} (log file)"
            elif ext in [".tmp", ".temp"]:
                return f"{base_desc} (temporary file)"
            elif ext in [".cache"]:
                return f"{base_desc} (cache file)"
            else:
                return f"{base_desc} ({ext} file)" if ext else base_desc

    def _format_size(self, size: int) -> str:
        """Format size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} PB"

    def get_summary(
        self, categorized_items: dict[str, list[SpaceItem]]
    ) -> dict[str, any]:
        """Get summary of analysis results."""
        total_items = sum(len(items) for items in categorized_items.values())
        total_size = sum(
            item.size for items in categorized_items.values() for item in items
        )

        safe_items = sum(
            len(items)
            for items in categorized_items.values()
            if items and items[0].safety_level == "safe"
        )
        safe_size = sum(
            item.size
            for items in categorized_items.values()
            for item in items
            if item.safety_level == "safe"
        )

        caution_items = sum(
            len(items)
            for items in categorized_items.values()
            if items and items[0].safety_level == "caution"
        )
        caution_size = sum(
            item.size
            for items in categorized_items.values()
            for item in items
            if item.safety_level == "caution"
        )

        return {
            "total_items": total_items,
            "total_size": total_size,
            "total_size_formatted": self._format_size(total_size),
            "safe_items": safe_items,
            "safe_size": safe_size,
            "safe_size_formatted": self._format_size(safe_size),
            "caution_items": caution_items,
            "caution_size": caution_size,
            "caution_size_formatted": self._format_size(caution_size),
            "categories": {
                category: {
                    "count": len(items),
                    "size": sum(item.size for item in items),
                    "size_formatted": self._format_size(
                        sum(item.size for item in items)
                    ),
                }
                for category, items in categorized_items.items()
            },
        }

    def get_top_culprits(
        self, categorized_items: dict[str, list[SpaceItem]], limit: int = 20
    ) -> list[SpaceItem]:
        """Get top space-wasting items."""
        all_items = []
        for items in categorized_items.values():
            all_items.extend(items)

        # Sort by size (largest first)
        all_items.sort(key=lambda x: x.size, reverse=True)

        return all_items[:limit]

    async def cleanup_safe_items(
        self, items: list[SpaceItem], dry_run: bool = True
    ) -> dict[str, any]:
        """Clean up safe items (with dry run option)."""
        results = {
            "deleted_items": [],
            "failed_items": [],
            "total_size_freed": 0,
            "dry_run": dry_run,
        }

        for item in items:
            if item.safety_level != "safe":
                continue

            try:
                if dry_run:
                    results["deleted_items"].append(
                        {
                            "path": str(item.path),
                            "size": item.size,
                            "size_formatted": self._format_size(item.size),
                            "type": item.type,
                            "category": item.category,
                        }
                    )
                    results["total_size_freed"] += item.size
                else:
                    # Actually delete the item
                    if item.path.is_file():
                        item.path.unlink()
                    elif item.path.is_dir():
                        shutil.rmtree(item.path)

                    results["deleted_items"].append(
                        {
                            "path": str(item.path),
                            "size": item.size,
                            "size_formatted": self._format_size(item.size),
                            "type": item.type,
                            "category": item.category,
                        }
                    )
                    results["total_size_freed"] += item.size

            except Exception as e:
                results["failed_items"].append(
                    {"path": str(item.path), "error": str(e)}
                )
                self.logger.error(f"Failed to delete {item.path}: {e}")

        results["total_size_freed_formatted"] = self._format_size(
            results["total_size_freed"]
        )
        return results

    def __del__(self):
        """Clean up thread pool executor."""
        if hasattr(self, "executor"):
            self.executor.shutdown(wait=False)
