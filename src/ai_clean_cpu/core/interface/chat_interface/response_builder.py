"""Response builder for generating formatted output."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from colorama import Fore, Style


class ResponseBuilder:
    """Builds formatted responses for the chat interface."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def build_directory_listing(self, contents: list[Path], current_path: Path) -> str:
        """Build directory listing response."""
        try:
            dirs = []
            files = []

            for p in contents:
                if p.is_dir():
                    dirs.append(f"{Fore.BLUE}📁 {p.name}/{Style.RESET_ALL}")
                else:
                    size = self._format_size(p.stat().st_size)
                    modified = datetime.fromtimestamp(p.stat().st_mtime).strftime(
                        "%Y-%m-%d %H:%M"
                    )
                    files.append(f"📄 {p.name} ({size}, modified: {modified})")

            result = [f"{Fore.YELLOW}Current directory contents:{Style.RESET_ALL}"]
            result.extend(sorted(dirs) + sorted(files))
            return "\n".join(result)

        except Exception as e:
            self.logger.error(f"Error building directory listing: {e}")
            return f"{Fore.RED}Could not list directory contents: {str(e)}{Style.RESET_ALL}"

    def build_empty_files_response(self, empty_files: list[Path]) -> str:
        """Build empty files response."""
        if not empty_files:
            return f"{Fore.GREEN}No empty files found.{Style.RESET_ALL}"

        result = [f"{Fore.CYAN}Found empty files:{Style.RESET_ALL}"]
        result.extend(f"  - {f.name} (0 B)" for f in empty_files)
        return "\n".join(result)

    def build_empty_directories_response(self, empty_dirs: list[Path]) -> str:
        """Build empty directories response."""
        if not empty_dirs:
            return f"{Fore.GREEN}No empty directories found.{Style.RESET_ALL}"

        result = [f"{Fore.CYAN}Found empty directories:{Style.RESET_ALL}"]
        result.extend(f"  - {d.name}/ (0 B)" for d in empty_dirs)
        return "\n".join(result)

    def build_disk_analysis_response(
        self,
        summary: dict[str, Any],
        top_culprits: list[Any],
        current_path: Path,
        analyzer,
    ) -> str:
        """Build disk analysis response."""
        try:
            result = [
                f"\n{Fore.GREEN}📊 Disk Space Analysis Results:{Style.RESET_ALL}",
                f"   📁 Directory: {current_path}",
                f"   📈 Total items: {summary['total_items']}",
                f"   💾 Total size: {summary['total_size_formatted']}",
                f"   ✅ Safe to delete: {summary['safe_items']} items ({summary['safe_size_formatted']})",
                f"   ⚠️  Review needed: {summary['caution_items']} items ({summary['caution_size_formatted']})",
                f"\n{Fore.YELLOW}📁 Categories found:{Style.RESET_ALL}",
            ]

            for category, info in summary["categories"].items():
                if info["count"] > 0:
                    result.append(
                        f"   {category:15} {info['count']:4d} items ({info['size_formatted']:>10})"
                    )

            if top_culprits:
                result.append(f"\n{Fore.CYAN}🎯 Top Space Wasters:{Style.RESET_ALL}")
                for i, item in enumerate(top_culprits, 1):
                    safety_icon = (
                        "✅"
                        if item.safety_level == "safe"
                        else "⚠️"
                        if item.safety_level == "caution"
                        else "❌"
                    )
                    result.append(
                        f"   {i:2d}. {safety_icon} {analyzer._format_size(item.size):>10} - {item.path.name}"
                    )
                    if len(str(item.path)) > 60:
                        result.append(f"       {str(item.path)[:57]}...")
                    else:
                        result.append(f"       {item.path}")

            result.append(
                f"\n{Fore.GREEN}💡 Potential savings: {summary['safe_size_formatted']} by cleaning safe items{Style.RESET_ALL}"
            )
            result.append(f"\n{Fore.CYAN}Commands:{Style.RESET_ALL}")
            result.append("   - Type 'clean disk' to clean up safe items")
            result.append("   - Type 'system' to analyze entire system")

            return "\n".join(result)

        except Exception as e:
            self.logger.error(f"Error building disk analysis response: {e}")
            return (
                f"{Fore.RED}Error building analysis response: {str(e)}{Style.RESET_ALL}"
            )

    def build_system_analysis_response(
        self, summary: dict[str, Any], top_culprits: list[Any], analyzer
    ) -> str:
        """Build system analysis response."""
        try:
            result = [
                f"\n{Fore.GREEN}🏠 User Directory Analysis Results:{Style.RESET_ALL}",
                f"   📈 Total items: {summary['total_items']}",
                f"   💾 Total size: {summary['total_size_formatted']}",
                f"   ✅ Safe to delete: {summary['safe_items']} items ({summary['safe_size_formatted']})",
                f"   ⚠️  Review needed: {summary['caution_items']} items ({summary['caution_size_formatted']})",
                f"\n{Fore.YELLOW}📁 Categories found:{Style.RESET_ALL}",
            ]

            for category, info in summary["categories"].items():
                if info["count"] > 0:
                    result.append(
                        f"   {category:15} {info['count']:4d} items ({info['size_formatted']:>10})"
                    )

            if top_culprits:
                result.append(f"\n{Fore.CYAN}🎯 Top Space Wasters:{Style.RESET_ALL}")
                for i, item in enumerate(top_culprits, 1):
                    safety_icon = (
                        "✅"
                        if item.safety_level == "safe"
                        else "⚠️"
                        if item.safety_level == "caution"
                        else "❌"
                    )
                    result.append(
                        f"   {i:2d}. {safety_icon} {analyzer._format_size(item.size):>10} - {item.path.name}"
                    )
                    if len(str(item.path)) > 60:
                        result.append(f"       {str(item.path)[:57]}...")
                    else:
                        result.append(f"       {item.path}")

            result.append(
                f"\n{Fore.GREEN}💡 Potential savings: {summary['safe_size_formatted']} by cleaning safe items{Style.RESET_ALL}"
            )
            result.append(f"\n{Fore.CYAN}Commands:{Style.RESET_ALL}")
            result.append("   - Type 'clean disk' to clean up safe items")
            result.append("   - Type 'disk' to analyze current directory only")

            return "\n".join(result)

        except Exception as e:
            self.logger.error(f"Error building system analysis response: {e}")
            return f"{Fore.RED}Error building system analysis response: {str(e)}{Style.RESET_ALL}"

    def build_error_response(self, error: str) -> str:
        """Build error response."""
        return f"{Fore.RED}Error: {error}{Style.RESET_ALL}"

    def build_success_response(self, message: str) -> str:
        """Build success response."""
        return f"{Fore.GREEN}{message}{Style.RESET_ALL}"

    def build_warning_response(self, message: str) -> str:
        """Build warning response."""
        return f"{Fore.YELLOW}{message}{Style.RESET_ALL}"

    def build_info_response(self, message: str) -> str:
        """Build info response."""
        return f"{Fore.CYAN}{message}{Style.RESET_ALL}"

    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
