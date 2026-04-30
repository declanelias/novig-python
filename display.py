"""Display formatting using Rich tables and panels."""

from datetime import datetime
from zoneinfo import ZoneInfo

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

ET = ZoneInfo("America/New_York")
console = Console()


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------

def display_balance(data: dict) -> None:
    balance = data.get("balance", "N/A")
    pos_cost = data.get("openPositionCost", "N/A")
    order_cost = data.get("openOrderCost", "N/A")
    credit = data.get("credit", "N/A")
    currency = data.get("currency", "")

    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    table.add_column("Label", style="bold")
    table.add_column("Value", justify="right")

    table.add_row("Balance", f"[bold green]{balance}[/bold green]")
    table.add_row("Open Position Cost", str(pos_cost))
    table.add_row("Open Order Cost", str(order_cost))
    table.add_row("Credit", str(credit))
    table.add_row("Currency", currency)

    console.print(Panel(table, title="[bold]Account Balance[/bold]", border_style="blue"))


# ---------------------------------------------------------------------------
# Markets
# ---------------------------------------------------------------------------

def display_market_list(markets: list[dict]) -> None:
    if not markets:
        console.print("[dim]No markets found.[/dim]")
        return

    table = Table(title="Markets", box=box.ROUNDED, show_lines=True)
    table.add_column("#", style="dim", justify="right")
    table.add_column("Description", style="bold cyan", max_width=42)
    table.add_column("League", justify="center", style="yellow")
    table.add_column("Matchup", max_width=22)
    table.add_column("Type", justify="center")
    table.add_column("Start", justify="center", style="magenta")
    table.add_column("Vol", justify="right")

    for i, m in enumerate(markets, 1):
        event = m.get("event", {})
        game = event.get("game", {})
        home = game.get("homeTeam", {})
        away = game.get("awayTeam", {})
        matchup = _format_matchup(away, home)
        league = game.get("league", "-")
        start = _format_start_time(game.get("scheduledStart"))
        vol = str(m.get("volume", "-"))

        table.add_row(
            str(i),
            m.get("description", "")[:42],
            league,
            matchup,
            m.get("type", "-"),
            start,
            vol,
        )

    console.print(table)


def display_market_detail(market: dict) -> None:
    event = market.get("event", {})
    game = event.get("game", {})
    home = game.get("homeTeam", {})
    away = game.get("awayTeam", {})

    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    table.add_column("Field", style="bold")
    table.add_column("Value")

    table.add_row("Market ID", f"[dim]{market.get('id', '')}[/dim]")
    table.add_row("Description", f"[cyan]{market.get('description', '')}[/cyan]")
    table.add_row("Type", market.get("type", "-"))
    table.add_row("Strike", str(market.get("strike", "-")))
    table.add_row("Volume", str(market.get("volume", "-")))
    table.add_row("Status", market.get("status", "-"))

    if game:
        table.add_row("League", game.get("league", "-"))
        table.add_row("Matchup", _format_matchup(away, home))
        table.add_row("Scheduled", _format_start_time(game.get("scheduledStart")))

    console.print(Panel(table, title="[bold]Market Detail[/bold]", border_style="cyan"))

    outcomes = market.get("outcomes", [])
    if outcomes:
        _display_outcomes(outcomes)


def _display_outcomes(outcomes: list[dict]) -> None:
    table = Table(title="Outcomes", box=box.ROUNDED)
    table.add_column("Idx", style="dim", justify="right")
    table.add_column("Outcome ID", style="bold")
    table.add_column("Status", justify="center")

    for o in outcomes:
        status = o.get("status", "")
        style = "green" if status == "TBD" else "dim"
        table.add_row(
            str(o.get("index", "-")),
            o.get("id", ""),
            Text(status, style=style),
        )

    console.print(table)


# ---------------------------------------------------------------------------
# Order Book
# ---------------------------------------------------------------------------

def display_book(data: dict) -> None:
    mid = data.get("marketId", "")
    desc = data.get("marketDescription", "")

    console.print(Panel(
        f"[bold cyan]{desc}[/bold cyan]\n[dim]{mid}[/dim]",
        border_style="cyan",
    ))

    ladders = data.get("outcomeLadders", [])
    if not ladders:
        console.print("[dim]No outcome ladders.[/dim]")
        return

    for ladder in ladders:
        oid = ladder.get("outcomeId", "")
        bids = ladder.get("bids", [])

        table = Table(
            title=f"Outcome {oid[:12]}...",
            box=box.ROUNDED,
        )
        table.add_column("Price", justify="right", style="green")
        table.add_column("Qty", justify="right", style="bold")
        table.add_column("Orig Qty", justify="right", style="dim")

        if not bids:
            table.add_row("-", "-", "-")
        else:
            for bid in bids:
                table.add_row(
                    str(bid.get("price", "-")),
                    str(bid.get("qty", "-")),
                    str(bid.get("originalQty", "-")),
                )

        console.print(table)


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

def display_orders(orders: list[dict]) -> None:
    if not orders:
        console.print("[dim]No orders.[/dim]")
        return

    table = Table(title="Orders", box=box.ROUNDED)
    table.add_column("ID", style="dim")
    table.add_column("Market", style="bold cyan", max_width=12)
    table.add_column("Outcome", max_width=12)
    table.add_column("Price", justify="right")
    table.add_column("Qty", justify="right", style="bold")
    table.add_column("Orig", justify="right", style="dim")
    table.add_column("Cur", justify="center")
    table.add_column("Status", justify="center")
    table.add_column("Time", style="magenta")

    for o in orders:
        status = o.get("status", "")
        status_style = "green" if status in ("ACTIVE", "OPEN") else "yellow" if status == "PENDING" else "dim"

        table.add_row(
            o.get("id", "")[:8],
            o.get("marketId", "")[:12],
            o.get("outcomeId", "")[:12],
            str(o.get("price", "-")),
            str(o.get("qty", "-")),
            str(o.get("originalQty", "-")),
            o.get("currency", "-"),
            Text(status, style=status_style),
            _format_start_time(o.get("timestamp")),
        )

    console.print(table)


def display_order_confirmation(order: dict) -> None:
    oid = order.get("id", "unknown")
    console.print(Panel(
        f"[bold green]Order placed[/bold green]\nID: [dim]{oid}[/dim]",
        border_style="green",
    ))


def display_order_preview(params: dict) -> None:
    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    table.add_column("Field", style="bold")
    table.add_column("Value")

    table.add_row("Outcome ID", f"[cyan]{params.get('outcomeId', '')}[/cyan]")
    table.add_row("Price", f"[bold]{params.get('price', '')}[/bold]")
    table.add_row("Qty", f"[bold]{params.get('qty', '')}[/bold]")
    table.add_row("Currency", params.get("currency", ""))
    table.add_row("TIF", params.get("tif", ""))

    console.print(Panel(table, title="[bold]Order Preview[/bold]", border_style="yellow"))


# ---------------------------------------------------------------------------
# Menu label helpers
# ---------------------------------------------------------------------------

def market_menu_label(market: dict, index: int) -> str:
    desc = market.get("description", "")[:36]
    game = market.get("event", {}).get("game", {})
    league = game.get("league", "-")
    home = game.get("homeTeam", {})
    away = game.get("awayTeam", {})
    matchup = _format_matchup(away, home)[:18]
    return f"  {index:<3} {desc:<36} {league:<8} {matchup}"


def order_menu_label(order: dict) -> str:
    oid = order.get("id", "")[:8]
    price = order.get("price", "-")
    qty = order.get("qty", "-")
    currency = order.get("currency", "")
    return f"  {oid}  {price:>6} x {qty:<6}  {currency}"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _format_start_time(raw: str | None) -> str:
    if not raw:
        return "-"
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(ET)
        return dt.strftime("%b %d %I:%M%p ET")
    except (ValueError, TypeError):
        return raw[:16] if raw else "-"


def _format_matchup(away: dict, home: dict) -> str:
    a = away.get("shortName") or away.get("name", "")
    h = home.get("shortName") or home.get("name", "")
    if a and h:
        return f"{a} @ {h}"
    return "-"
