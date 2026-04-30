"""Account balance queries."""

from client import Client, handle_api_call


@handle_api_call
def get_balance(client: Client) -> dict:
    """Fetch account balance, position cost, order cost, credit."""
    return client.get("/nbx/v2/emm/account/balance")
