"""
Command definitions and configuration.
"""

import json
from pathlib import Path
from typing import Any


def load_commands() -> dict[str, Any]:
    """Load commands from JSON file."""
    commands_file = (
        Path(__file__).parent / "interface" / "chat_interface" / "commands.json"
    )
    try:
        with commands_file.open() as f:
            data = json.load(f)
            return data.get("commands", {})
    except Exception as e:
        print(f"Error loading commands: {e}")
        return {}


def get_numbered_commands() -> dict[str, str]:
    """Get only numbered commands (1, 2, 3, etc.) for interactive menu."""
    commands = load_commands()
    return {
        cmd_id: cmd_data.get("name", "Unknown command")
        for cmd_id, cmd_data in commands.items()
        if cmd_id.isdigit()
    }


def get_command_info(cmd_id: str) -> dict[str, Any]:
    """Get command information by ID."""
    commands = load_commands()
    return commands.get(cmd_id, {})


def get_all_commands() -> dict[str, Any]:
    """Get all commands including natural language ones."""
    commands = load_commands()
    return commands
