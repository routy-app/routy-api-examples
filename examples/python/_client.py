"""Shared helpers for every example script.

Usage:
    from _client import session, request_with_retry, have_quota, BASE_URL

Reads ROUTY_API_TOKEN and optional ROUTY_API_BASE_URL from .env or the environment.
Retries on HTTP 429 honoring Retry-After; falls back to capped exponential backoff.
"""
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

BASE_URL = os.getenv("ROUTY_API_BASE_URL", "https://platform.routy.app/api").rstrip("/")
TOKEN = os.environ.get("ROUTY_API_TOKEN")

if not TOKEN or TOKEN == "paste-your-token-here":
    sys.exit("ROUTY_API_TOKEN is not set. Copy .env.example to .env and paste your token.")


def session() -> requests.Session:
    s = requests.Session()
    s.headers.update(
        {
            "Authorization": f"ApiKey {TOKEN}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
    )
    return s


def request_with_retry(
    s: requests.Session,
    method: str,
    path: str,
    max_retries: int = 5,
    **kwargs,
) -> requests.Response:
    """Call BASE_URL + path. Retry on 429 using Retry-After or capped backoff."""
    url = f"{BASE_URL}{path}" if path.startswith("/") else f"{BASE_URL}/{path}"
    for attempt in range(max_retries):
        r = s.request(method, url, **kwargs)
        if r.status_code == 429:
            wait = int(r.headers.get("Retry-After", min(2 ** attempt, 60)))
            print(f"  rate-limited, sleeping {wait}s", file=sys.stderr)
            time.sleep(wait)
            continue
        r.raise_for_status()
        return r
    r.raise_for_status()
    return r


def fetch_my_limits(s: requests.Session) -> dict:
    return request_with_retry(s, "GET", "/v1/my/limits").json()


def have_quota(limits_payload: dict, quota_key: str) -> bool:
    """True if the caller's plan includes this quota with a non-zero limit."""
    quotas = limits_payload.get("data", {}).get("quotas") or limits_payload.get("quotas", [])
    for q in quotas:
        if q.get("name") == quota_key and (q.get("limit") or 0) > 0:
            return True
    return False


def skip_if_not(limits_payload: dict, quota_key: str, label: str) -> bool:
    """Print a short message and return True if this feature is not available."""
    if not have_quota(limits_payload, quota_key):
        print(f"Skipping {label}: quota '{quota_key}' is not on your plan.")
        return True
    return False
