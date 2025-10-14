"""Main chat interface that coordinates all components."""

import asyncio
import logging
from pathlib import Path

from .command_handler import CommandHandler
from .response_builder import ResponseBuilder


def _run_async(coro):
    """Run a coroutine with proper cancellation cleanup."""
    loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(loop)
        task = loop.create_task(coro)
        try:
            return loop.run_until_complete(task)
        except KeyboardInterrupt:
            task.cancel()
            raise
        finally:
            pending = asyncio.all_tasks(loop)
            for t in pending:
                t.cancel()
            if pending:
                loop.run_until_complete(
                    asyncio.gather(*pending, return_exceptions=True)
                )
    finally:
        loop.close()


def _safe_resolve(p: Path) -> Path:
    """Safely resolve a path, expanding user home directory."""
    return p.expanduser().resolve()


def _is_within(root: Path, target: Path) -> bool:
    """Check if target path is within the root directory."""
    try:
        target.relative_to(root)
        return True
    except ValueError:
        return False


class CleanupAssistant:
    """Main chat interface for the AI Cleanup Assistant."""

    def __init__(self):
        self.current_path = Path.cwd()
        self.logger = logging.getLogger(__name__)
        self.file_index: dict[str, dict] = {}
        self.history: list[str] = []
        self.disk_analyzer = None

        # Initialize components
        self.command_handler = CommandHandler()
        self.response_builder = ResponseBuilder()

        # Register methods with command handler
        self._register_methods()

    def _register_methods(self):
        """Register all available methods with the command handler."""
        self.command_handler.register_method(
            "analyze_system_wide", self._analyze_system_wide
        )
        self.command_handler.register_method(
            "interactive_cleanup", self._interactive_cleanup
        )
        self.command_handler.register_method(
            "analyze_disk_space", self._analyze_disk_space
        )
        self.command_handler.register_method(
            "delete_empty_items", self._delete_empty_items
        )
        self.command_handler.register_method(
            "delete_temp_files", self._delete_temp_files
        )
        self.command_handler.register_method(
            "delete_cache_files", self._delete_cache_files
        )
        self.command_handler.register_method("delete_log_files", self._delete_log_files)
        self.command_handler.register_method("list_contents", self.list_contents)
        self.command_handler.register_method(
            "change_directory", self._change_directory_prompt
        )
        self.command_handler.register_method("show_help", self.show_help)
        self.command_handler.register_method("exit_app", lambda: "exit")

        # Natural language methods
        self.command_handler.register_method("find_empty_files", self._find_empty_files)
        self.command_handler.register_method(
            "find_empty_directories", self._find_empty_directories
        )

    def handle_command(self, user_input: str) -> str:
        """Process user input and return response."""
        try:
            self.history.append(user_input)
            return self.command_handler.process_command(user_input)
        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            return self.response_builder.build_error_response(str(e))

    def show_help(self) -> str:
        """Show help message."""
        return self.command_handler.get_help_text()

    def list_contents(self) -> str:
        """List directory contents."""
        try:
            contents = list(self.current_path.iterdir())
            return self.response_builder.build_directory_listing(
                contents, self.current_path
            )
        except Exception as e:
            self.logger.error(f"Error listing contents: {e}")
            return self.response_builder.build_error_response(
                f"Could not list directory contents: {str(e)}"
            )

    def _find_empty_files(self) -> str:
        """Find empty files in current directory."""
        try:
            empty_files = [
                f
                for f in self.current_path.rglob("*")
                if f.is_file() and f.stat().st_size == 0
            ]
            return self.response_builder.build_empty_files_response(empty_files)
        except Exception as e:
            self.logger.error(f"Error finding empty files: {e}")
            return self.response_builder.build_error_response(
                f"Error finding empty files: {str(e)}"
            )

    def _find_empty_directories(self) -> str:
        """Find empty directories in current directory."""
        try:
            empty_dirs = [
                d
                for d in self.current_path.rglob("*")
                if d.is_dir() and not any(d.iterdir())
            ]
            return self.response_builder.build_empty_directories_response(empty_dirs)
        except Exception as e:
            self.logger.error(f"Error finding empty directories: {e}")
            return self.response_builder.build_error_response(
                f"Error finding empty directories: {str(e)}"
            )

    def _change_directory_prompt(self) -> str:
        """Prompt user for directory to change to."""
        suggestions = ["desktop", "downloads", "documents", "home", ".."]

        result = [
            self.response_builder.build_info_response(
                f"Current directory: {self.current_path}"
            )
        ]
        result.append(self.response_builder.build_warning_response("Quick options:"))
        for i, suggestion in enumerate(suggestions, 1):
            result.append(f"  {i}. {suggestion}")

        result.append(
            self.response_builder.build_success_response(
                "Type the directory name or path to change to it"
            )
        )
        return "\n".join(result)

    def _get_disk_analyzer(self):
        """Get or create disk analyzer instance."""
        if self.disk_analyzer is None:
            try:
                from ai_clean_cpu.core.analyzer.progress_analyzer import (
                    ProgressAwareDiskAnalyzer,
                )

                self.disk_analyzer = ProgressAwareDiskAnalyzer(max_workers=6)
            except Exception as e:
                self.logger.error(f"Error initializing disk analyzer: {e}")
                return None
        return self.disk_analyzer

    def _analyze_disk_space(self) -> str:
        """Analyze disk space in current directory."""
        try:
            analyzer = self._get_disk_analyzer()
            if not analyzer:
                return self.response_builder.build_error_response(
                    "Could not initialize disk analyzer."
                )

            print(
                self.response_builder.build_info_response(
                    f"🔍 Analyzing disk space in: {self.current_path}"
                )
            )
            print(
                self.response_builder.build_warning_response(
                    "This may take a moment..."
                )
            )
            print(
                self.response_builder.build_warning_response(
                    "Press Ctrl+C to cancel at any time."
                )
            )

            # Run analysis with proper task management
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                task = loop.create_task(analyzer.analyze_directory(self.current_path))
                categorized_items = loop.run_until_complete(task)
                summary = analyzer.get_summary(categorized_items)
            except KeyboardInterrupt:
                self.logger.info("Disk analysis interrupted by user")
                if "task" in locals():
                    task.cancel()
                return self.response_builder.build_warning_response(
                    "Analysis cancelled by user."
                )
            finally:
                try:
                    pending = asyncio.all_tasks(loop)
                    for task in pending:
                        task.cancel()
                    if pending:
                        loop.run_until_complete(
                            asyncio.gather(*pending, return_exceptions=True)
                        )
                except Exception as e:
                    self.logger.debug(f"Error cleaning up tasks: {e}")
                finally:
                    loop.close()

            # Build response
            top_culprits = analyzer.get_top_culprits(categorized_items, limit=10)
            return self.response_builder.build_disk_analysis_response(
                summary, top_culprits, self.current_path, analyzer
            )

        except Exception as e:
            self.logger.error(f"Error in disk analysis: {e}")
            return self.response_builder.build_error_response(
                f"Error analyzing disk space: {str(e)}"
            )

    def _analyze_system_wide(self) -> str:
        """Analyze entire system for space wasters."""
        try:
            analyzer = self._get_disk_analyzer()
            if not analyzer:
                return self.response_builder.build_error_response(
                    "Could not initialize disk analyzer."
                )

            print(
                self.response_builder.build_info_response(
                    "🏠 Analyzing your user directories..."
                )
            )
            print(
                self.response_builder.build_warning_response(
                    "This will scan your home directory and safe user areas only."
                )
            )
            print(
                self.response_builder.build_warning_response(
                    "This may take several minutes..."
                )
            )
            print(
                self.response_builder.build_warning_response(
                    "Press Ctrl+C to cancel at any time."
                )
            )

            # Run system-wide analysis with progress monitoring
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                task = loop.create_task(analyzer.analyze_system_wide_with_progress())
                categorized_items = loop.run_until_complete(task)
                summary = analyzer.get_summary(categorized_items)
            except KeyboardInterrupt:
                self.logger.info("System analysis interrupted by user")
                if "task" in locals():
                    task.cancel()
                return self.response_builder.build_warning_response(
                    "Analysis cancelled by user."
                )
            finally:
                try:
                    pending = asyncio.all_tasks(loop)
                    for task in pending:
                        task.cancel()
                    if pending:
                        loop.run_until_complete(
                            asyncio.gather(*pending, return_exceptions=True)
                        )
                except Exception as e:
                    self.logger.debug(f"Error cleaning up tasks: {e}")
                finally:
                    loop.close()

            # Build response
            top_culprits = analyzer.get_top_culprits(categorized_items, limit=15)
            return self.response_builder.build_system_analysis_response(
                summary, top_culprits, analyzer
            )

        except Exception as e:
            self.logger.error(f"Error in system analysis: {e}")
            return self.response_builder.build_error_response(
                f"Error analyzing system: {str(e)}"
            )

    def _interactive_cleanup(self) -> str:
        """Interactive cleanup that walks through each item."""
        try:
            self.logger.info("Starting interactive cleanup...")

            # First, analyze the current directory to find items
            analyzer = self._get_disk_analyzer()
            if not analyzer:
                return self.response_builder.build_error_response(
                    "Failed to initialize disk analyzer"
                )

            # Start progress monitoring
            analyzer.start_progress_monitoring()

            # Analyze current directory using async helper
            try:
                categorized_items = _run_async(
                    analyzer.analyze_directory_with_progress(self.current_path)
                )
            except KeyboardInterrupt:
                analyzer.stop_progress_monitoring()
                return self.response_builder.build_warning_response(
                    "Analysis cancelled by user"
                )
            finally:
                analyzer.stop_progress_monitoring()

            if not categorized_items:
                return self.response_builder.build_info_response(
                    "No items found to clean up in current directory"
                )

            # Build interactive cleanup interface
            result = [
                self.response_builder.build_success_response(
                    "🔍 Interactive Cleanup - Review Items"
                )
            ]
            result.append(
                f"Found {len(categorized_items)} categories of items to review:\n"
            )

            total_size = 0
            for category, items in categorized_items.items():
                if items:
                    category_size = sum(item.size for item in items)
                    total_size += category_size
                    result.append(
                        f"📁 {category.replace('_', ' ').title()}: {len(items)} items ({self._format_size(category_size)})"
                    )

            result.append(
                f"\n💾 Total potential space to free: {self._format_size(total_size)}"
            )
            result.append(
                self.response_builder.build_warning_response(
                    "\n⚠️  This is a preview. Use individual commands to safely delete items."
                )
            )
            result.append(
                self.response_builder.build_info_response("\n💡 Commands you can use:")
            )
            result.append("  • 'delete temp' - Delete temporary files")
            result.append("  • 'delete cache' - Delete cache files")
            result.append("  • 'delete logs' - Delete log files")
            result.append("  • 'delete empty' - Delete empty files")
            result.append("  • 'analyze' - See detailed breakdown")

            return "\n".join(result)

        except Exception as e:
            self.logger.error(f"Error in interactive cleanup: {e}")
            return self.response_builder.build_error_response(
                f"Error during interactive cleanup: {e}"
            )

    def _format_size(self, size_bytes: int) -> str:
        """Format bytes into human readable format."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"

    def _delete_empty_items(self) -> str:
        """Delete empty files and directories."""
        try:
            self.logger.info("Starting empty items cleanup...")

            analyzer = self._get_disk_analyzer()
            if not analyzer:
                return self.response_builder.build_error_response(
                    "Failed to initialize disk analyzer"
                )

            # Start progress monitoring
            analyzer.start_progress_monitoring()

            # Find empty items
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                categorized_items = loop.run_until_complete(
                    analyzer.analyze_directory(self.current_path)
                )
            except KeyboardInterrupt:
                analyzer.stop_progress_monitoring()
                return self.response_builder.build_warning_response(
                    "Analysis cancelled by user"
                )
            finally:
                analyzer.stop_progress_monitoring()
                loop.close()

            empty_items = categorized_items.get(
                "empty_files", []
            ) + categorized_items.get("empty_directories", [])

            if not empty_items:
                return self.response_builder.build_info_response(
                    "No empty items found to delete"
                )

            # Delete empty items
            deleted_count = 0
            total_size = 0

            for item in empty_items:
                try:
                    if item.path.is_file():
                        item.path.unlink()
                        deleted_count += 1
                        total_size += item.size
                        self.logger.info(f"Deleted empty file: {item.path}")
                    elif item.path.is_dir():
                        item.path.rmdir()
                        deleted_count += 1
                        total_size += item.size
                        self.logger.info(f"Deleted empty directory: {item.path}")
                except Exception as e:
                    self.logger.warning(f"Could not delete {item.path}: {e}")

            return self.response_builder.build_success_response(
                f"✅ Deleted {deleted_count} empty items, freed {self._format_size(total_size)}"
            )

        except Exception as e:
            self.logger.error(f"Error deleting empty items: {e}")
            return self.response_builder.build_error_response(
                f"Error during cleanup: {e}"
            )

    def _delete_temp_files(self) -> str:
        """Delete temporary files."""
        return self._delete_by_category("temp_files", "temporary files")

    def _delete_cache_files(self) -> str:
        """Delete cache files."""
        return self._delete_by_category("cache_files", "cache files")

    def _delete_log_files(self) -> str:
        """Delete log files."""
        return self._delete_by_category("log_files", "log files")

    def _delete_by_category(self, category: str, description: str) -> str:
        """Generic method to delete files by category."""
        try:
            self.logger.info(f"Starting {description} cleanup...")

            analyzer = self._get_disk_analyzer()
            if not analyzer:
                return self.response_builder.build_error_response(
                    "Failed to initialize disk analyzer"
                )

            # Start progress monitoring
            analyzer.start_progress_monitoring()

            # Find items in category
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                categorized_items = loop.run_until_complete(
                    analyzer.analyze_directory(self.current_path)
                )
            except KeyboardInterrupt:
                analyzer.stop_progress_monitoring()
                return self.response_builder.build_warning_response(
                    "Analysis cancelled by user"
                )
            finally:
                analyzer.stop_progress_monitoring()
                loop.close()

            items = categorized_items.get(category, [])

            if not items:
                return self.response_builder.build_info_response(
                    f"No {description} found to delete"
                )

            # Delete items
            deleted_count = 0
            total_size = 0

            for item in items:
                try:
                    if item.path.is_file():
                        item.path.unlink()
                        deleted_count += 1
                        total_size += item.size
                        self.logger.info(f"Deleted {description}: {item.path}")
                    elif item.path.is_dir():
                        import shutil

                        shutil.rmtree(item.path)
                        deleted_count += 1
                        total_size += item.size
                        self.logger.info(
                            f"Deleted {description} directory: {item.path}"
                        )
                except Exception as e:
                    self.logger.warning(f"Could not delete {item.path}: {e}")

            return self.response_builder.build_success_response(
                f"✅ Deleted {deleted_count} {description}, freed {self._format_size(total_size)}"
            )

        except Exception as e:
            self.logger.error(f"Error deleting {description}: {e}")
            return self.response_builder.build_error_response(
                f"Error during cleanup: {e}"
            )
