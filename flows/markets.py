"""Market browsing, detail, and order book flows."""

from simple_term_menu import TerminalMenu

from client import Client, ClientError
from common import prompt, console
from config import LEAGUES
from markets import (
    get_open_markets,
    get_single_market,
    get_book,
    filter_consensus,
    filter_tradable,
)
from display import display_market_detail, display_book, market_menu_label
from flows.trading import flow_trade_for_market


PAGE_SIZE = 20


def flow_open_markets(client: Client) -> None:
    """Browse tradable open markets; clicking one walks into Place Order."""
    league = _pick_league()
    markets = get_open_markets(client, market_type="MONEY", league=league)

    if not isinstance(markets, list):
        markets = []

    markets = filter_consensus(markets)
    markets = filter_tradable(markets)

    if not markets:
        console.print("[dim]No tradable open markets found.[/dim]")
        return

    page = 0
    while True:
        start = page * PAGE_SIZE
        page_markets = markets[start:start + PAGE_SIZE]
        has_more = start + PAGE_SIZE < len(markets)

        selected = _select_market(page_markets, has_more, start)

        if selected is None:
            return
        if selected == "next":
            page += 1
            continue

        _show_market_actions(client, selected)
        return


def flow_market_detail(client: Client) -> None:
    """Look up a single market by ID."""
    market_id = prompt("Market ID")
    if not market_id:
        return
    market = get_single_market(client, market_id)
    display_market_detail(market)


def flow_order_book(client: Client) -> None:
    """View order book for a market."""
    market_id = prompt("Market ID")
    if not market_id:
        return
    book = get_book(client, market_id)
    display_book(book)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _pick_league() -> str | None:
    labels = ["  All Leagues"] + [f"  {lg}" for lg in LEAGUES]
    menu = TerminalMenu(labels, title="\n  Filter by league:\n")
    index = menu.show()

    if index is None or index == 0:
        return None
    return LEAGUES[index - 1]


def _select_market(
    markets: list[dict], has_more: bool, offset: int = 0,
) -> dict | str | None:
    labels = [market_menu_label(m, offset + i) for i, m in enumerate(markets, 1)]

    if has_more:
        labels.append("  Next page -->")
    labels.append("  Back")

    menu = TerminalMenu(labels, title="\n  Select a market:\n")
    index = menu.show()

    if index is None:
        return None

    nav_start = len(markets)
    if has_more and index == nav_start:
        return "next"
    if index == len(labels) - 1:
        return None

    return markets[index]


def _show_market_actions(client: Client, market: dict) -> None:
    """Render the selected market, show its book, then offer to place an order."""
    display_market_detail(market)

    book = _try_fetch_book(client, market.get("id", ""))
    if book:
        display_book(book)

    flow_trade_for_market(client, market, book)


def _try_fetch_book(client: Client, market_id: str) -> dict | None:
    if not market_id:
        return None
    try:
        return get_book(client, market_id)
    except ClientError:
        return None
