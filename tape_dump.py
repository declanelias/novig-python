#!/usr/bin/env python3
"""Connect to Novig /tape and dump every message verbatim.

Reuses env from the sibling .env (same vars exchange-feed-service uses).
Default subscribe channel is "tape"; override via argv[1].

Deps: pip install websocket-client
"""

import json
import os
import pathlib
import sys
import urllib.request

from websocket import create_connection


def load_env(path: pathlib.Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def get_token() -> str:
    payload = json.dumps({
        "grant_type": "client_credentials",
        "client_id": os.environ["NOVIG_CLIENT_ID"],
        "client_secret": os.environ["NOVIG_CLIENT_SECRET"],
    }).encode()
    req = urllib.request.Request(
        os.environ["NOVIG_EMM_AUTH_URL"],
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())["access_token"]


def main() -> None:
    load_env(pathlib.Path(__file__).with_name(".env"))
    channel = sys.argv[1] if len(sys.argv) > 1 else "tape"

    token = get_token()
    url = f"{os.environ['NOVIG_WS_URL'].rstrip('/')}/tape"
    print(f"# connecting to {url} (subscribe={channel!r})", file=sys.stderr)

    ws = create_connection(url, header=[f"Authorization: Bearer {token}"])
    ws.send(json.dumps({"event": "subscribe", "data": channel}))
    print("# subscribed; dumping messages (ctrl-c to stop)", file=sys.stderr)

    while True:
        raw = ws.recv()
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            print(f"NON-JSON: {raw!r}")
            continue
        event = obj.get("event")
        if event == "ping":
            ws.send(json.dumps({"event": "pong", "data": {"message": "pong"}}))
            continue
        if event not in ("place", "fill"):
            continue
        print(raw)


if __name__ == "__main__":
    main()
