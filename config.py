"""Environment configuration and authentication helpers."""

import os
from typing import Literal

from dotenv import load_dotenv

load_dotenv()


Env = Literal["PROD", "QA", "LOCAL"]
Currency = Literal["CASH", "COIN"]
TimeInForce = Literal["GTC", "GTT", "IOC", "FOK"]

DEFAULT_TIF: TimeInForce = "GTC"
DEFAULT_CURRENCY: Currency = "CASH"

ENV_CONFIG = {
    "PROD": {
        "token_url": "https://api.novig.us/nbx/v1/auth/emm-token",
        "api_base": "https://api.novig.us",
        "audience": "https://api.novig.us",
    },
    "QA": {
        "token_url": "https://api-qa.novig.us/nbx/v1/auth/emm-token",
        "api_base": "https://api-qa.novig.us",
        "audience": "https://api-qa.novig.us",
    },
}

LEAGUES = [
    "NBA", "NFL", "MLB", "NHL", "NCAAF", "NCAAB", "NCAAWB",
    "WNBA", "UFC", "MLS", "EPL", "BUNDESLIGA", "SERIE_A",
    "LA_LIGA", "LIGUE_1", "CHAMPIONS_LEAGUE", "EUROPA_LEAGUE",
    "WTA", "ATP", "PGA", "TGL", "BOXING",
]


def get_env() -> Env:
    return os.environ.get("NOVIG_ENV", "QA").upper()


def get_api_base() -> str:
    return ENV_CONFIG[get_env()]["api_base"]


def get_token_url() -> str:
    return ENV_CONFIG[get_env()]["token_url"]


def get_audience() -> str:
    return ENV_CONFIG[get_env()]["audience"]


def get_credentials() -> tuple[str, str]:
    """Return (client_id, client_secret) from env vars."""
    return (
        os.environ.get("NOVIG_CLIENT_ID", ""),
        os.environ.get("NOVIG_CLIENT_SECRET", ""),
    )


def is_authenticated() -> bool:
    cid, secret = get_credentials()
    return bool(cid and secret)
