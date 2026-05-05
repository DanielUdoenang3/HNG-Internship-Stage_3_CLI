"""Utility functions for CLI display and formatting."""

import sys
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.spinner import Spinner
from rich.live import Live


console = Console()


class Spinner:
    """Simple spinner for loading indicators."""

    def __init__(self, text: str = "Loading"):
        self.text = text
        self.spinner_chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.current = 0

    def start(self):
        """Start the spinner (non-blocking)."""
        pass

    def stop(self):
        """Stop the spinner."""
        pass


def print_success(message: str) -> None:
    """Print success message."""
    console.print(f"[green]✓[/green] {message}")


def print_error(message: str) -> None:
    """Print error message."""
    console.print(f"[red]✗[/red] {message}")


def print_info(message: str) -> None:
    """Print info message."""
    console.print(f"[cyan]ℹ[/cyan] {message}")


def print_warning(message: str) -> None:
    """Print warning message."""
    console.print(f"[yellow]⚠[/yellow] {message}")


def format_table(data: List[Dict[str, Any]], columns: List[str]) -> None:
    """Format and print data as a rich table."""
    table = Table(show_header=True, header_style="bold cyan")

    # Add columns
    for col in columns:
        table.add_column(col, style="white")

    # Add rows
    for row in data:
        row_values = []
        for col in columns:
            value = row.get(col, "N/A")
            # Handle various data types
            if isinstance(value, bool):
                value = "Yes" if value else "No"
            elif isinstance(value, float):
                value = f"{value:.2f}"
            elif value is None:
                value = "N/A"
            else:
                value = str(value)
            row_values.append(value)
        table.add_row(*row_values)

    console.print(table)


def print_json(data: Any) -> None:
    """Print data as formatted JSON."""
    import json

    console.print_json(data=data)


def format_date(timestamp: Optional[str]) -> str:
    """Format timestamp for display."""
    if not timestamp:
        return "N/A"
    try:
        dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return timestamp


def format_profile_table(profiles: List[Dict[str, Any]]) -> None:
    """Format profiles data as a table."""
    if not profiles:
        print_info("No profiles found")
        return

    # Extract columns to display
    columns = [
        "id",
        "name",
        "gender",
        "gender_probability",
        "age",
        "age_group",
        "country_name",
        "country_probability",
    ]

    table = Table(show_header=True, header_style="bold cyan", box=None)

    # Add columns
    for col in columns:
        table.add_column(col, style="white", overflow="fold")

    # Add rows
    for profile in profiles:
        row_values = []
        for col in columns:
            value = profile.get(col, "N/A")
            if isinstance(value, float):
                value = f"{value:.2f}"
            elif value is None:
                value = "N/A"
            else:
                value = str(value)[:20]  # Truncate long values
            row_values.append(value)
        table.add_row(*row_values)

    console.print(table)


def format_paginator_info(
    page: int, limit: int, total: int, total_pages: int
) -> None:
    """Print pagination information."""
    start = (page - 1) * limit + 1
    end = min(page * limit, total)

    info = f"Page {page}/{total_pages} | Showing {start}-{end} of {total} results"
    console.print(f"[dim]{info}[/dim]")


def print_loading(text: str) -> None:
    """Print loading indicator."""
    console.print(f"[cyan]{text}...[/cyan]", end="\r")


def clear_line() -> None:
    """Clear the current line."""
    sys.stdout.write("\033[K")
    sys.stdout.flush()
