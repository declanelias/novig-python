"""Menu-driven interactive shell for Novig CLI."""

from simple_term_menu import TerminalMenu
from rich.console import Console
from rich.panel import Panel

from client import Client, ClientError
from config import is_authenticated, get_env
from common import clear_screen, pause
from portfolio import get_balance
from flows import (
    flow_open_markets,
    flow_market_detail,
    flow_order_book,
    flow_balance,
    flow_orders,
    flow_place_order,
    flow_batch_orders,
    flow_cancel_all,
)


console = Console()

PUBLIC_ITEMS = [
    ("Open Markets", flow_open_markets),
    ("Market Detail", flow_market_detail),
    ("Order Book", flow_order_book),
]

TRADING_ITEMS = [
    ("Balance", flow_balance),
    ("Orders", flow_orders),
    ("Place Order", flow_place_order),
    ("Batch Orders", flow_batch_orders),
    ("Cancel All (Kill)", flow_cancel_all),
]


def start_shell(client: Client) -> None:
    """Entry point -- menu-driven interactive loop."""
    clear_screen()
    _print_welcome(client)

    while True:
        choice = _show_main_menu()
        if choice is None:
            break

        name, flow_fn = choice
        if name == "__quit__":
            break
        if flow_fn is None:
            continue

        clear_screen()
        try:
            flow_fn(client)
        except ClientError as e:
            console.print(f"\n[red]Error:[/red] {e.message}")
        except KeyboardInterrupt:
            console.print("\n[dim]Cancelled.[/dim]")

        pause()
        clear_screen()

    _shutdown(client)


def _show_main_menu() -> tuple | None:
    labels = _build_labels()
    actions = _build_actions()

    menu = TerminalMenu(
        labels,
        title="\n  Select an option:\n",
        skip_empty_entries=True,
    )
    index = menu.show()

    if index is None:
        return None
    return actions[index]


def _build_labels() -> list[str]:
    labels = ["-- Markets --"]
    for name, _ in PUBLIC_ITEMS:
        labels.append(f"    {name}")
    labels.append("")

    labels.append("-- Trading --")
    for name, _ in TRADING_ITEMS:
        labels.append(f"    {name}")
    labels.append("")

    labels.append("  Quit")
    return labels


def _build_actions() -> list[tuple | None]:
    actions: list[tuple | None] = [None]
    for item in PUBLIC_ITEMS:
        actions.append(item)
    actions.append(None)

    actions.append(None)
    for item in TRADING_ITEMS:
        actions.append(item)
    actions.append(None)

    actions.append(("__quit__", None))
    return actions


def _print_welcome(client: Client) -> None:
    env = get_env()
    banner = f"[bold cyan]Novig CLI[/bold cyan] [dim]v0.1[/dim]  [yellow]{env}[/yellow]"
    lines = [banner]

    try:
        data = get_balance(client)
        balance = data.get("balance", "N/A")
        currency = data.get("currency", "")
        lines.append(f"Balance: [bold green]{balance} {currency}[/bold green]")
    except ClientError:
        lines.append("[dim]Could not fetch balance[/dim]")

    console.print(Panel(
        "\n".join(lines),
        border_style="cyan",
        padding=(1, 2),
    ))


def _shutdown(client: Client) -> None:
    console.print("\n[dim]Goodbye.[/dim]")
    client.close()
