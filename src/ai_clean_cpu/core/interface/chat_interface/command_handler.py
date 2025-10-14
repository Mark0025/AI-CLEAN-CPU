"""Command handler for processing user input and routing to appropriate methods."""

import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

from colorama import Fore, Style


class CommandHandler:
    """Handles command processing and routing."""

    def __init__(self, config_path: str = None):
        self.logger = logging.getLogger(__name__)
        self.config_path = config_path or Path(__file__).parent / "commands.json"
        self.config = self._load_config()
        self.method_registry: dict[str, Callable] = {}

    def _load_config(self) -> dict[str, Any]:
        """Load command configuration from JSON file."""
        try:
            with self.config_path.open() as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            return {"commands": {}, "natural_language": {}, "responses": {}}

    def register_method(self, method_name: str, method: Callable):
        """Register a method that can be called by commands."""
        self.method_registry[method_name] = method
        self.logger.debug(f"Registered method: {method_name}")

    def process_command(self, user_input: str) -> str | None:
        """Process user input and return appropriate response."""
        try:
            command = user_input.strip()

            # Check for numbered commands first
            if command in self.config["commands"]:
                return self._execute_numbered_command(command)

            # Check for natural language commands
            nl_response = self._process_natural_language(command.lower())
            if nl_response:
                return nl_response

            # Return unknown command response
            return self._get_unknown_command_response()

        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            return f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}"

    def _execute_numbered_command(self, command: str) -> str:
        """Execute a numbered command."""
        command_config = self.config["commands"][command]
        method_name = command_config["method"]

        if method_name in self.method_registry:
            try:
                return self.method_registry[method_name]()
            except Exception as e:
                self.logger.error(f"Error executing {method_name}: {e}")
                return f"{Fore.RED}Error executing command: {str(e)}{Style.RESET_ALL}"
        else:
            return f"{Fore.RED}Command method '{method_name}' not registered{Style.RESET_ALL}"

    def _process_natural_language(self, text: str) -> str | None:
        """Process natural language commands."""
        nl_config = self.config["natural_language"]

        # Check each category
        for category, patterns in nl_config.items():
            if any(pattern in text for pattern in patterns):
                return self._handle_natural_language_category(category, text)

        return None

    def _handle_natural_language_category(self, category: str, text: str) -> str | None:
        """Handle specific natural language categories."""
        if category == "directory_listing" and "list_contents" in self.method_registry:
            return self.method_registry["list_contents"]()

        elif category == "empty_files" and "find_empty_files" in self.method_registry:
            return self.method_registry["find_empty_files"]()

        elif (
            category == "empty_directories"
            and "find_empty_directories" in self.method_registry
        ):
            return self.method_registry["find_empty_directories"]()

        elif category == "navigation" and "change_directory" in self.method_registry:
            return self.method_registry["change_directory"]()

        elif category == "deletion" and "delete_empty_items" in self.method_registry:
            return self.method_registry["delete_empty_items"]()

        elif (
            category == "disk_analysis" and "analyze_disk_space" in self.method_registry
        ):
            return self.method_registry["analyze_disk_space"]()

        elif (
            category == "interactive_cleanup"
            and "interactive_cleanup" in self.method_registry
        ):
            return self.method_registry["interactive_cleanup"]()

        elif (
            category == "system_analysis"
            and "analyze_system_wide" in self.method_registry
        ):
            return self.method_registry["analyze_system_wide"]()

        return None

    def _get_unknown_command_response(self) -> str:
        """Get response for unknown commands."""
        responses = self.config["responses"]
        suggestions = responses.get("suggestions", [])

        result = [f"{Fore.YELLOW}{responses['unknown_command']}{Style.RESET_ALL}"]
        for suggestion in suggestions:
            result.append(f"- {suggestion}")

        return "\n".join(result)

    def get_help_text(self) -> str:
        """Generate help text from configuration."""
        responses = self.config["responses"]
        commands = self.config["commands"]

        result = [
            f"{Fore.GREEN}{responses['welcome']}{Style.RESET_ALL}",
            "",
            f"{Fore.CYAN}Most Useful Tools:{Style.RESET_ALL}",
        ]

        for num, cmd in commands.items():
            result.append(f"   {num}  - {cmd['name']} ({cmd['description']})")

        result.extend(
            [
                "",
                f"{Fore.YELLOW}{responses['help_prompt']}{Style.RESET_ALL}",
                f"{Fore.YELLOW}{responses['history_prompt']}{Style.RESET_ALL}",
                f"{Fore.YELLOW}{responses['cancel_prompt']}{Style.RESET_ALL}",
                "",
                f"{Fore.GREEN}{responses['ai_protection']}{Style.RESET_ALL}",
            ]
        )

        return "\n".join(result)
