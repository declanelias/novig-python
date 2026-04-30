"""Market query operations."""

from client import Client, handle_api_call


# Outcome statuses that mean "still tradable". Anything else (WIN, LOSS, VOID,
# PUSH, CANCELLED, SETTLED, ...) is a resolved outcome and cannot accept new
# orders.
_ACTIVE_OUTCOME_STATUSES = {"TBD", "OPEN", "ACTIVE", ""}

# Market statuses we reject outright. `/markets/open` should only ever return
# open markets, but staleness and race conditions are real -- be defensive.
_CLOSED_MARKET_STATUSES = {"CLOSED", "SETTLED", "RESOLVED", "CANCELLED", "SUSPENDED"}


@handle_api_call
def get_open_markets(
    client: Client,
    market_type: str | None = None,
    league: str | None = None,
) -> list[dict]:
    """Fetch open markets with optional filters."""
    params = {}
    if market_type:
        params["marketType"] = market_type
    if league:
        params["league"] = league
    return client.get("/nbx/v2/emm/markets/open", params=params or None)


@handle_api_call
def get_single_market(client: Client, market_id: str) -> dict:
    return client.get(f"/nbx/v2/emm/markets/{market_id}")


@handle_api_call
def get_book(client: Client, market_id: str) -> dict:
    """Fetch order book with outcome ladders."""
    return client.get(f"/nbx/v2/emm/book/{market_id}")


def filter_consensus(markets: list[dict]) -> list[dict]:
    """Keep only consensus markets."""
    return [m for m in markets if m.get("isConsensus") is True]


def filter_by_league(markets: list[dict], league: str | None) -> list[dict]:
    if not league:
        return markets
    return [
        m for m in markets
        if m.get("event", {}).get("game", {}).get("league", "").upper() == league.upper()
    ]


def filter_tradable(markets: list[dict]) -> list[dict]:
    """Keep only markets that can actually accept new orders right now.

    A market is tradable iff its status is not a terminal one AND it has at
    least one outcome still in an active status. This is the filter that
    prevents the "copied outcome id is invalid when I paste it into Place
    Order" bug.
    """
    return [m for m in markets if _is_tradable(m)]


def active_outcomes(market: dict) -> list[dict]:
    """Outcomes on a market that currently accept orders."""
    return [o for o in market.get("outcomes", []) if _is_active_outcome(o)]


def _is_tradable(market: dict) -> bool:
    status = (market.get("status") or "").upper()
    if status in _CLOSED_MARKET_STATUSES:
        return False
    return bool(active_outcomes(market))


def _is_active_outcome(outcome: dict) -> bool:
    status = (outcome.get("status") or "").upper()
    return status in _ACTIVE_OUTCOME_STATUSES
