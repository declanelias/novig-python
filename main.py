"""Novig CLI -- entry point."""

from config import get_api_base, is_authenticated
from auth import authenticate
from client import Client
from shell import start_shell


def main() -> None:
    if not is_authenticated():
        print("Set NOVIG_CLIENT_ID and NOVIG_CLIENT_SECRET in .env to use.")
        return

    token, expires_at = authenticate()
    client = Client(
        access_token=token,
        expires_at=expires_at,
        api_base=get_api_base(),
        reauth=authenticate,
    )
    start_shell(client)


if __name__ == "__main__":
    main()
