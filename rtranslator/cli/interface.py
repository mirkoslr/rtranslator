from rich.console import Console
from rich.panel import Panel

console = Console()

def print_banner():
    banner = (
        "[bold cyan]rTranslator[/bold cyan]\n"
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
    