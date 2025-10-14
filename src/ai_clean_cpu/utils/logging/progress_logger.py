"""Enhanced logging utility with loguru and real-time progress monitoring."""

import sys
import threading
import time
from pathlib import Path
from typing import Any

from colorama import Fore, Style, init
from loguru import logger

# Initialize colorama
init()


class ProgressLogger:
    """Enhanced logger with progress monitoring and real-time updates."""

    def __init__(self, log_file: str | None = None):
        self.log_file = log_file or f"logs/cleanup_{time.strftime('%Y%m%d_%H%M%S')}.log"
        self.logs_txt_file = "logs/logs.txt"
        self.progress_data: dict[str, Any] = {}
        self.is_running = False
        self.progress_thread: threading.Thread | None = None

        # Configure loguru
        self._setup_logger()

    def _setup_logger(self):
        """Setup loguru logger with proper formatting."""
        # Remove default handler
        logger.remove()

        # Add console handler with colors
        logger.add(
            sys.stdout,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO",
            colorize=True,
        )

        # Add file handler for detailed logs
        Path(self.log_file).parent.mkdir(exist_ok=True)
        logger.add(
            self.log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="10 MB",
            retention="7 days",
        )

        # Add simple logs.txt handler
        logger.add(
            self.logs_txt_file,
            format="{time:HH:mm:ss} | {level} | {message}",
            level="INFO",
            rotation="5 MB",
            retention="3 days",
        )

    def start_progress_monitoring(self, operation: str, total_items: int = 0):
        """Start progress monitoring for an operation."""
        self.progress_data = {
            "operation": operation,
            "total_items": total_items,
            "processed_items": 0,
            "start_time": time.time(),
            "current_directory": "",
            "status": "starting",
        }
        self.is_running = True

        # Start progress display thread
        self.progress_thread = threading.Thread(
            target=self._display_progress, daemon=True
        )
        self.progress_thread.start()

        logger.info(f"🚀 Starting {operation}")

    def update_progress(
        self, processed: int = 1, current_dir: str = "", status: str = "processing"
    ):
        """Update progress information."""
        if self.is_running:
            self.progress_data["processed_items"] += processed
            self.progress_data["current_directory"] = current_dir
            self.progress_data["status"] = status

    def stop_progress_monitoring(self, success: bool = True):
        """Stop progress monitoring."""
        self.is_running = False
        if self.progress_thread:
            self.progress_thread.join(timeout=1)

        elapsed = time.time() - self.progress_data["start_time"]
        if success:
            logger.success(
                f"✅ Completed {self.progress_data['operation']} in {elapsed:.1f}s"
            )
        else:
            logger.error(
                f"❌ Failed {self.progress_data['operation']} after {elapsed:.1f}s"
            )

    def _display_progress(self):
        """Display real-time progress updates."""
        while self.is_running:
            try:
                elapsed = time.time() - self.progress_data["start_time"]
                processed = self.progress_data["processed_items"]
                total = self.progress_data["total_items"]
                current_dir = self.progress_data["current_directory"]
                status = self.progress_data["status"]

                # Calculate progress percentage
                if total > 0:
                    progress_pct = (processed / total) * 100
                    progress_bar = self._create_progress_bar(progress_pct)
                    progress_text = (
                        f"[{progress_bar}] {progress_pct:.1f}% ({processed}/{total})"
                    )
                else:
                    progress_text = f"Processed: {processed} items"

                # Create status line
                status_line = f"\r{Fore.CYAN}🔄 {status.upper()}{Style.RESET_ALL} | {progress_text} | {elapsed:.1f}s"
                if current_dir:
                    # Truncate long paths
                    display_dir = (
                        current_dir
                        if len(current_dir) < 50
                        else "..." + current_dir[-47:]
                    )
                    status_line += f" | {Fore.YELLOW}{display_dir}{Style.RESET_ALL}"

                # Print status line (overwrite previous)
                print(status_line, end="", flush=True)

                time.sleep(0.5)  # Update every 500ms

            except Exception as e:
                logger.debug(f"Error in progress display: {e}")
                break

    def _create_progress_bar(self, percentage: float, width: int = 20) -> str:
        """Create a visual progress bar."""
        filled = int(width * percentage / 100)
        bar = "█" * filled + "░" * (width - filled)
        return f"{Fore.GREEN}{bar}{Style.RESET_ALL}"

    def log_ai_protection(self, file_path: str):
        """Log AI file protection."""
        logger.info(f"🛡️  Protecting AI conversation file: {file_path}")

    def log_directory_scan(self, directory: str):
        """Log directory scanning."""
        logger.info(f"📁 Scanning directory: {directory}")

    def log_analysis_complete(self, items_found: int, total_size: str):
        """Log analysis completion."""
        logger.success(f"📊 Analysis complete: {items_found} items, {total_size} total")

    def log_error(self, error: str, context: str = ""):
        """Log error with context."""
        if context:
            logger.error(f"❌ {context}: {error}")
        else:
            logger.error(f"❌ {error}")

    def log_warning(self, warning: str, context: str = ""):
        """Log warning with context."""
        if context:
            logger.warning(f"⚠️  {context}: {warning}")
        else:
            logger.warning(f"⚠️  {warning}")

    def log_info(self, message: str, context: str = ""):
        """Log info message with context."""
        if context:
            logger.info(f"ℹ️  {context}: {message}")
        else:
            logger.info(f"ℹ️  {message}")

    def log_success(self, message: str, context: str = ""):
        """Log success message with context."""
        if context:
            logger.success(f"✅ {context}: {message}")
        else:
            logger.success(f"✅ {message}")


# Global logger instance
progress_logger = ProgressLogger()
