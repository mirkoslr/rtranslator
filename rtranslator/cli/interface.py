"""Provide Rich-based console output for the rTranslator CLI.

Display the application banner, status messages, language package
tables, and translation progress indicators.
"""
from rtranslator import __version__
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def print_banner():
    banner = (
        "[bold cyan]rTranslator[/bold cyan]\n"
        f"[dim]Version {__version__}[/dim]\n"
        "[dim]Decentralized translation over Reticulum[/dim]"
    )
    console.print(
        Panel(
            banner,
            border_style="cyan",
            expand=False,
        )
    )

def print_success(message):
    console.print(f"[bold green]SUCCESS:[/bold green] {message}")

def print_error(message):
    console.print(f"[bold red]ERROR:[/bold red] {message}")

def print_info(message):
    console.print(f"[bold cyan]INFO:[/bold cyan] {message}")


def print_language_table(packages, title="Language packages"):
    if not packages:
        print_info("No language packages found")
        return

    table = Table(
        title=title,
        header_style="bold cyan",
    )

    table.add_column("Source", style="white")
    table.add_column("Target", style="white")
    table.add_column("Version", justify="center")

    for package in packages:
        source = (
            f"{package['from_name']} ({package['from_code']})"
        )

        target = (
            f"{package['to_name']} ({package['to_code']})"
        )

        table.add_row(
            source,
            target,
            package["version"],
        )

    console.print(table)

def translation_status(message="Translating..."):
    """Return a Rich status context for translation operations."""
    return console.status(
        f"[bold cyan]{message}",
        spinner="dots",
    )
