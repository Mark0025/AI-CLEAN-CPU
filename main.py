#!/usr/bin/env python3
"""
AI Cleanup Assistant - Main Entry Point
"""

from ai_clean_cpu.core.interface.cli import cli


def main() -> None:
    """Main entry point for the AI Cleanup Assistant."""
    # Use standard Click invocation - no sys.path hacks needed
    cli()


if __name__ == "__main__":
    main()
