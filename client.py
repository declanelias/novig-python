"""Novig API client wrapper with unified error handling and token refresh."""

import time
from typing import Any, Callable

import requests


ReauthFn = Callable[[], tuple[str, float]]


class ClientError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def handle_api_call(func):
    """Decorator that converts requests exceptions into ClientError."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else 0
            body = ""
            if e.response is not None:
                try:
                    body = e.response.json().get("message", e.response.text[:200])
                except Exception:
                    body = e.response.text[:200]

            if status == 401:
                raise ClientError(f"Authentication failed: {body}")
            elif status == 400:
                raise ClientError(f"Bad request: {body}")
            elif status == 404:
                raise ClientError(f"Not found: {body}")
            elif status == 429:
                raise ClientError(f"Rate limited: {body}")
            else:
                raise ClientError(f"HTTP {status}: {body}")
        except requests.exceptions.Timeout:
            raise ClientError("Request timed out")
        except requests.exceptions.ConnectionError as e:
            raise ClientError(f"Connection error: {e}")
    return wrapper


class Client:
    """Authenticated Novig API session that keeps its bearer token fresh.

    Refresh strategy is two-pronged: proactively before each request if the
    stored expiry has passed, and reactively on a 401 in case the server
    rejects the token ahead of schedule.
    """

    def __init__(
        self,
        access_token: str,
        expires_at: float,
        api_base: str,
        reauth: ReauthFn | None = None,
    ):
        self._token = access_token
        self._expires_at = expires_at
        self._base = api_base
        self._reauth = reauth
        self._session = requests.Session()
        self._apply_token()

    @property
    def base_url(self) -> str:
        return self._base

    @property
    def session(self) -> requests.Session:
        return self._session

    def get(self, path: str, params: dict | None = None) -> Any:
        resp = self._request("GET", path, params=params)
        resp.raise_for_status()
        if resp.status_code == 204 or not resp.content:
            return {}
        return resp.json()

    def post(self, path: str, json: Any = None) -> Any:
        resp = self._request("POST", path, json=json)
        resp.raise_for_status()
        if resp.status_code == 204 or not resp.content:
            return {}
        return resp.json()

    def delete(self, path: str) -> Any:
        resp = self._request("DELETE", path)
        resp.raise_for_status()
        if resp.status_code == 204 or not resp.content:
            return {"status": "success"}
        return resp.json()

    def close(self) -> None:
        self._session.close()

    # ---- internal ---------------------------------------------------------

    def _apply_token(self) -> None:
        self._session.headers.update({
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        })

    def _refresh_token(self) -> bool:
        """Fetch a new token via the reauth callback. Returns True on success."""
        if self._reauth is None:
            return False
        self._token, self._expires_at = self._reauth()
        self._apply_token()
        return True

    def _refresh_if_expired(self) -> None:
        if self._reauth is None:
            return
        if time.time() >= self._expires_at:
            self._refresh_token()

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        self._refresh_if_expired()
        url = f"{self._base}{path}"
        resp = self._session.request(method, url, **kwargs)

        if resp.status_code == 401 and self._refresh_token():
            resp = self._session.request(method, url, **kwargs)

        return resp
