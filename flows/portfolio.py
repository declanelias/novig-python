"""Account balance and order viewing flows."""

from simple_term_menu import TerminalMenu

from client import Client
from common import console
from portfolio import get_balance
from orders import get_all_orders
from display import display_balance, display_orders, order_menu_label


def flow_balance(client: Client) -> None:
    response = get_balance(client)
    display_balance(response)


def flow_orders(client: Client) -> None:
    """View all orders, optionally filter by status."""
    orders = get_all_orders(client)
    if not isinstance(orders, list):
        orders = []

    if not orders:
        console.print("[dim]No orders found.[/dim]")
        return

    display_orders(orders)
