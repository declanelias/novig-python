"""OAuth2 client-credentials authentication for Novig API."""

import time

import requests

from config import get_token_url, get_audience, get_credentials


# Refresh this many seconds before the token's advertised expiry so we never
# race the server's clock.
EXPIRY_SAFETY_WINDOW_SEC = 60


def authenticate() -> tuple[str, float]:
    """Exchange client credentials for a bearer token.

    Returns:
        (access_token, expires_at_unix_ts) — expires_at already has the safety
        window subtracted, so callers can compare directly against time.time().

    Raises:
        RuntimeError on auth failure
    """
    client_id, client_secret = get_credentials()

    payload = {
        "audience": get_audience(),
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }

    resp = requests.post(
        get_token_url(),
        headers={"Content-Type": "application/json"},
        json=payload,
    )

    if not resp.ok:
        raise RuntimeError(f"Auth failed ({resp.status_code}): {resp.text[:200]}")

    data = resp.json()
    token = data.get("access_token")
    if not token:
        raise RuntimeError("No access_token in auth response")

    expires_in = int(data.get("expires_in", 3600))
    effective_ttl = max(EXPIRY_SAFETY_WINDOW_SEC, expires_in - EXPIRY_SAFETY_WINDOW_SEC)
    expires_at = time.time() + effective_ttl

    return token, expires_at
