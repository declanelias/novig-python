"""Order placement and cancellation flows."""

from simple_term_menu import TerminalMenu

from client import Client
from common import prompt, confirm, console
from config import DEFAULT_CURRENCY
from markets import active_outcomes
from orders import build_order_params, place_order, place_batch_orders, cancel_all_orders
from display import display_order_preview, display_order_confirmation


def flow_place_order(client: Client) -> None:
    """Direct-entry single order flow (for when you already have an outcome ID)."""
    outcome_id = prompt("Outcome ID")
    if not outcome_id:
        return
    _collect_and_place(client, outcome_id)


def flow_trade_for_market(
    client: Client,
    market: dict,
    book: dict | None = None,
) -> None:
    """Place an order on a market you've already selected.

    Walks the user through: pick outcome -> price -> qty -> currency -> TIF ->
    preview -> confirm. The outcome picker only lists active outcomes, so the
    IDs we hand to build_order_params are guaranteed to be valid for trading.
    """
    outcomes = active_outcomes(market)
    if not outcomes:
        console.print("[dim]No active outcomes on this market.[/dim]")
        return

    if not confirm("Place an order on this market?"):
        return

    outcome = _pick_outcome(outcomes, book)
    if outcome is None:
        return

    _collect_and_place(client, outcome.get("id", ""))


def flow_batch_orders(client: Client) -> None:
    """Interactive batch order placement."""
    orders: list[dict] = []
    num = 1

    console.print("[bold]Batch Orders[/bold] -- type 'done' to submit, 'cancel' to abort.\n")

    while True:
        console.print(f"[bold]--- Order #{num} ---[/bold]")
        outcome_id = prompt("Outcome ID (or 'done'/'cancel')")
        if not outcome_id:
            continue

        if outcome_id.lower() == "done":
            if not orders:
                console.print("[dim]No orders to place.[/dim]")
                return
            break
        if outcome_id.lower() == "cancel":
            console.print("[dim]Aborted.[/dim]")
            return

        params = _collect_order_params(outcome_id)
        if params is None:
            continue

        orders.append(params)
        console.print(f"[green]Order #{num} added.[/green]\n")
        num += 1

    console.print(f"\n[bold]Batch summary: {len(orders)} order(s)[/bold]")
    for i, o in enumerate(orders, 1):
        console.print(
            f"  {i}. {o['outcomeId'][:12]}... @ {o['price']} x {o['qty']} {o['currency']}"
        )

    if not confirm("Place all orders?"):
        console.print("[dim]Cancelled.[/dim]")
        return

    results = place_batch_orders(client, orders)
    if isinstance(results, list):
        for r in results:
            display_order_confirmation(r)
    else:
        console.print("[green]Batch orders placed.[/green]")


def flow_cancel_all(client: Client) -> None:
    """Kill switch -- cancel all open orders."""
    console.print("[bold red]WARNING:[/bold red] This will cancel ALL open orders.")
    if not confirm("Are you sure?"):
        console.print("[dim]Aborted.[/dim]")
        return

    cancel_all_orders(client)
    console.print("[green]All orders cancelled.[/green]")


# ---------------------------------------------------------------------------
# Order-building helpers
# ---------------------------------------------------------------------------

def _collect_and_place(client: Client, outcome_id: str) -> None:
    params = _collect_order_params(outcome_id)
    if params is None:
        return

    display_order_preview(params)
    if not confirm("Confirm order?"):
        console.print("[dim]Cancelled.[/dim]")
        return

    response = place_order(client, params)
    display_order_confirmation(response)


def _collect_order_params(outcome_id: str) -> dict | None:
    price = _prompt_price()
    if price is None:
        return None

    qty = _prompt_qty()
    if qty is None:
        return None

    currency = _prompt_currency()
    tif = _prompt_tif()

    ttl = None
    if tif == "GTT":
        ttl = _prompt_ttl()
        if ttl is None:
            return None

    return build_order_params(outcome_id, price, qty, currency, tif, ttl)


def _pick_outcome(outcomes: list[dict], book: dict | None) -> dict | None:
    """Menu for selecting which outcome on a market to trade."""
    bid_by_outcome = _index_best_bids(book) if book else {}

    labels = [_outcome_menu_label(o, bid_by_outcome.get(o.get("id", ""))) for o in outcomes]
    labels.append("  Cancel")

    menu = TerminalMenu(labels, title="\n  Select an outcome:\n")
    index = menu.show()

    if index is None or index == len(outcomes):
        return None
    return outcomes[index]


def _index_best_bids(book: dict) -> dict[str, dict]:
    """Map outcomeId -> best (highest-price) bid dict."""
    result: dict[str, dict] = {}
    for ladder in book.get("outcomeLadders", []):
        oid = ladder.get("outcomeId", "")
        bids = ladder.get("bids", [])
        if oid and bids:
            result[oid] = bids[0]
    return result


def _outcome_menu_label(outcome: dict, best_bid: dict | None) -> str:
    idx = outcome.get("index", "?")
    oid = outcome.get("id", "")
    if best_bid:
        price = best_bid.get("price", "-")
        qty = best_bid.get("qty", "-")
        bid_str = f"best bid {price} x {qty}"
    else:
        bid_str = "no bids"
    return f"  [{idx}] {oid[:16]}...  ({bid_str})"


# ---------------------------------------------------------------------------
# Input helpers
# ---------------------------------------------------------------------------

def _prompt_price() -> float | None:
    raw = prompt("Price (0.001-0.999)")
    if not raw:
        return None
    try:
        price = float(raw)
        if not 0 < price < 1:
            console.print("[red]Price must be between 0 and 1.[/red]")
            return None
        return price
    except ValueError:
        console.print(f"[red]Invalid price: {raw}[/red]")
        return None


def _prompt_qty() -> int | None:
    raw = prompt("Quantity (min currency units)")
    if not raw:
        return None
    try:
        qty = int(raw)
        if qty <= 0:
            console.print("[red]Quantity must be positive.[/red]")
            return None
        return qty
    except ValueError:
        console.print(f"[red]Invalid quantity: {raw}[/red]")
        return None


def _prompt_currency() -> str:
    raw = prompt("Currency (CASH/COIN)", default="CASH")
    if raw and raw.upper() in ("CASH", "COIN"):
        return raw.upper()
    return DEFAULT_CURRENCY


def _prompt_tif() -> str:
    raw = prompt("TIF (GTC/GTT/IOC/FOK)", default="GTC")
    if raw and raw.upper() in ("GTC", "GTT", "IOC", "FOK"):
        return raw.upper()
    return "GTC"


def _prompt_ttl() -> int | None:
    raw = prompt("TTL (ms)")
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        console.print("[red]Invalid TTL.[/red]")
        return None
