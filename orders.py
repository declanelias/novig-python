"""Order placement and management operations."""

from typing import Any
from client import Client, handle_api_call
from config import DEFAULT_TIF, DEFAULT_CURRENCY


def build_order_params(
    outcome_id: str,
    price: float,
    qty: int,
    currency: str = DEFAULT_CURRENCY,
    tif: str = DEFAULT_TIF,
    ttl: int | None = None,
    flags: str | None = None,
) -> dict[str, Any]:
    """Build an order payload dict."""
    params: dict[str, Any] = {
        "outcomeId": outcome_id,
        "price": price,
        "qty": qty,
        "currency": currency,
        "tif": tif,
    }
    if ttl is not None:
        params["ttl"] = ttl
    if flags is not None:
        params["flags"] = flags
    return params


@handle_api_call
def place_order(client: Client, params: dict) -> dict:
    return client.post("/nbx/v2/emm/orders/place", json=params)


@handle_api_call
def place_batch_orders(client: Client, orders: list[dict]) -> list[dict]:
    return client.post("/nbx/v2/emm/orders/batch", json=orders)


@handle_api_call
def get_all_orders(
    client: Client,
    currency: str | None = None,
    status: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    market_status: str | None = None,
) -> list[dict]:
    params: dict[str, Any] = {}
    if currency:
        params["currency"] = currency
    if status:
        params["status"] = status
    if limit is not None:
        params["limit"] = limit
    if offset is not None:
        params["offset"] = offset
    if market_status:
        params["marketStatus"] = market_status
    return client.get("/nbx/v2/emm/orders/all", params=params or None)


@handle_api_call
def cancel_all_orders(client: Client) -> dict:
    """Kill switch -- cancel every open order."""
    return client.delete("/nbx/v2/emm/kill")
