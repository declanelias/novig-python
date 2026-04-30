"""Shared CLI utilities -- prompts, clipboard, screen control."""

import os

from rich.prompt import Prompt, Confirm
from rich.console import Console

console = Console()


def prompt(label: str, default: str | None = None) -> str | None:
    """Prompt user for input. Returns None on empty/cancel."""
    try:
        value = Prompt.ask(label, default=default, console=console)
        return value.strip() if value and value.strip() else None
    except (EOFError, KeyboardInterrupt):
        return None


def confirm(label: str) -> bool:
    """Yes/no confirmation prompt."""
    try:
        return Confirm.ask(label, console=console)
    except (EOFError, KeyboardInterrupt):
        return False


def copy_to_clipboard(text: str) -> bool:
    """Cross-platform clipboard copy. Returns True on success."""
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except Exception:
        return False


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause() -> None:
    try:
        console.input("\n[dim]Press Enter to continue...[/dim]")
    except (EOFError, KeyboardInterrupt):
        pass
