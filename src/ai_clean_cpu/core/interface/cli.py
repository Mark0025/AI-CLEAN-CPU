#!/usr/bin/env python3
"""
AI Cleanup Assistant - Clean CLI Interface
"""

from pathlib import Path

import click
from ai_clean_cpu.core.commands import get_numbered_commands
from ai_clean_cpu.core.interface.chat_interface.main_interface import CleanupAssistant
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Confirm, Prompt
from rich.table import Table

console = Console()


class CleanupCLI:
    def __init__(self):
        self.assistant = CleanupAssistant()
        self.current_path = Path.cwd()
        self.commands = get_numbered_commands()

    def show_welcome(self):
        """Show welcome message with Rich formatting."""
        welcome_text = """
🤖 AI Cleanup Assistant - Clean & Simple

Choose what you want to do:
        """

        console.print(Panel(welcome_text, title="Welcome", border_style="blue"))

        # Create a table for commands
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Command", style="cyan", width=8)
        table.add_column("Description", style="white")

        # Load commands from module
        for cmd_id, cmd_name in self.commands.items():
            table.add_row(cmd_id, cmd_name)

        console.print(table)
        console.print("\n💡 Just type the number (1, 2, 3, etc.)")
        console.print("💡 Use 'cleanup --help' for command-line mode")
        console.print("🛡️  Your AI files (.claude, .cursor, .warp) are protected!\n")

    def handle_interactive_command(self, command: str) -> str:
        """Handle interactive command using JSON system."""
        try:
            return self.assistant.handle_command(command)
        except Exception as e:
            return f"Error: {e}"

    def run_interactive_menu(self):
        """Run the interactive menu using JSON commands."""
        while True:
            console.clear()
            self.show_welcome()

            choice = Prompt.ask("Enter your choice", choices=list(self.commands.keys()))

            if choice == "8":  # Exit
                console.print("[green]Goodbye![/green]")
                break

            # Show progress for long-running commands
            if choice in ["1", "2", "3"]:  # Analysis commands
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                ) as progress:
                    task = progress.add_task("Processing...", total=None)

                    try:
                        result = self.handle_interactive_command(choice)
                        progress.update(task, description="✅ Complete!")
                        console.print(
                            Panel(result, title="Result", border_style="green")
                        )
                    except KeyboardInterrupt:
                        progress.update(task, description="❌ Cancelled")
                        console.print("[yellow]Operation cancelled by user[/yellow]")
                    except Exception as e:
                        progress.update(task, description="❌ Error")
                        console.print(f"[red]Error: {e}[/red]")
            else:
                # Quick commands
                try:
                    result = self.handle_interactive_command(choice)
                    console.print(Panel(result, title="Result", border_style="blue"))
                except Exception as e:
                    console.print(f"[red]Error: {e}[/red]")

            if choice != "8":
                Prompt.ask("\nPress Enter to continue...")


@click.group()
@click.pass_context
def cli(ctx):
    """AI Cleanup Assistant - Clean up your disk space efficiently."""
    ctx.ensure_object(dict)
    ctx.obj["cli"] = CleanupCLI()


@cli.command()
@click.pass_context
def scan(ctx):
    """Scan user directories for space hogs."""
    cli_obj = ctx.obj["cli"]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Scanning user directories...", total=None)

        try:
            result = cli_obj.assistant.handle_command("1")
            progress.update(task, description="✅ Scan complete!")
            console.print(Panel(result, title="Scan Results", border_style="green"))
        except KeyboardInterrupt:
            progress.update(task, description="❌ Scan cancelled")
            console.print("[yellow]Scan cancelled by user[/yellow]")
        except Exception as e:
            progress.update(task, description="❌ Scan failed")
            console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.pass_context
def interactive(ctx):
    """Interactive cleanup - walk through each item."""
    cli_obj = ctx.obj["cli"]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Analyzing current directory...", total=None)

        try:
            result = cli_obj.assistant.handle_command("2")
            progress.update(task, description="✅ Analysis complete!")
            console.print(
                Panel(result, title="Interactive Cleanup", border_style="blue")
            )
        except KeyboardInterrupt:
            progress.update(task, description="❌ Analysis cancelled")
            console.print("[yellow]Analysis cancelled by user[/yellow]")
        except Exception as e:
            progress.update(task, description="❌ Analysis failed")
            console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.pass_context
def analyze(ctx):
    """Analyze current directory for space wasters."""
    cli_obj = ctx.obj["cli"]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Analyzing current directory...", total=None)

        try:
            result = cli_obj.assistant.handle_command("3")
            progress.update(task, description="✅ Analysis complete!")
            console.print(
                Panel(result, title="Directory Analysis", border_style="yellow")
            )
        except KeyboardInterrupt:
            progress.update(task, description="❌ Analysis cancelled")
            console.print("[yellow]Analysis cancelled by user[/yellow]")
        except Exception as e:
            progress.update(task, description="❌ Analysis failed")
            console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.pass_context
def empty(ctx):
    """Find and delete empty files and directories."""
    cli_obj = ctx.obj["cli"]

    if Confirm.ask("Are you sure you want to delete empty files and directories?"):
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Finding and deleting empty items...", total=None)

            try:
                result = cli_obj.assistant.handle_command("4")
                progress.update(task, description="✅ Cleanup complete!")
                console.print(
                    Panel(result, title="Empty Items Cleanup", border_style="green")
                )
            except KeyboardInterrupt:
                progress.update(task, description="❌ Cleanup cancelled")
                console.print("[yellow]Cleanup cancelled by user[/yellow]")
            except Exception as e:
                progress.update(task, description="❌ Cleanup failed")
                console.print(f"[red]Error: {e}[/red]")
    else:
        console.print("[yellow]Cleanup cancelled by user[/yellow]")


@cli.command()
@click.pass_context
def list(ctx):
    """List directory contents."""
    cli_obj = ctx.obj["cli"]

    try:
        result = cli_obj.assistant.handle_command("5")
        console.print(Panel(result, title="Directory Contents", border_style="cyan"))
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.argument("path", required=False)
@click.pass_context
def cd(ctx, path):
    """Change directory."""
    cli_obj = ctx.obj["cli"]

    if path:
        try:
            result = cli_obj.assistant.handle_command(f"6 {path}")
            console.print(Panel(result, title="Directory Change", border_style="blue"))
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
    else:
        # Show current directory and ask for new path
        console.print(f"Current directory: {cli_obj.current_path}")
        new_path = Prompt.ask("Enter new directory path")
        try:
            result = cli_obj.assistant.handle_command(f"6 {new_path}")
            console.print(Panel(result, title="Directory Change", border_style="blue"))
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.pass_context
def help_cmd(ctx):
    """Show help information."""
    cli_obj = ctx.obj["cli"]

    try:
        result = cli_obj.assistant.handle_command("7")
        console.print(Panel(result, title="Help", border_style="magenta"))
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command()
@click.pass_context
def interactive_menu(ctx):
    """Start interactive menu mode."""
    cli_obj = ctx.obj["cli"]

    while True:
        console.clear()
        cli_obj.show_welcome()

        choice = Prompt.ask(
            "Enter your choice", choices=["1", "2", "3", "4", "5", "6", "7", "8"]
        )

        if choice == "1":
            ctx.invoke(scan)
        elif choice == "2":
            ctx.invoke(interactive)
        elif choice == "3":
            ctx.invoke(analyze)
        elif choice == "4":
            ctx.invoke(empty)
        elif choice == "5":
            ctx.invoke(list)
        elif choice == "6":
            ctx.invoke(cd)
        elif choice == "7":
            ctx.invoke(help_cmd)
        elif choice == "8":
            console.print("[green]Goodbye![/green]")
            break

        if choice != "8":
            Prompt.ask("\nPress Enter to continue...")


if __name__ == "__main__":
    cli()
