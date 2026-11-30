#!/usr/bin/env python3
"""Measure the Nous Research fair-share q value and emit one JSON line."""
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone

DEFAULT_KEY = "sk-nous-Bdwpu6PSCVGHZZwLYwUIpVgrY5gGpYZl"
KEY = os.environ.get("NOUS_KEY", DEFAULT_KEY).strip()
URL = "https://inference-api.nousresearch.com/v1/chat/completions"
MODEL = os.environ.get("NOUS_MODEL", "upstage/solar-mini4:free")


def emit(record):
    print(json.dumps(record), flush=True)


def main():
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # Invalid messages payload returns 400 but still exposes fair-share headers
    # when tags are present, avoiding completion-token consumption.
    body = {
        "model": MODEL,
        "messages": "q-probe",
        "max_tokens": 1,
        "stream": False,
        "tags": ["user=opencode"],
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + KEY,
            "User-Agent": "Mozilla/5.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            headers = {k.lower(): v for k, v in r.headers.items()}
            policy = headers.get("ratelimit-policy", "")
            match = re.search(r"q=(\d+)", policy)
            q = int(match.group(1)) if match else None
            rem_req = headers.get("x-ratelimit-remaining-requests", "")
            rem_tok = headers.get("x-ratelimit-remaining-tokens", "")
            emit(
                {
                    "ts": ts,
                    "q": q,
                    "policy": policy,
                    "remaining_requests": int(rem_req) if rem_req.isdigit() else None,
                    "remaining_tokens": int(rem_tok) if rem_tok.isdigit() else None,
                    "http_status": r.status,
                }
            )
    except urllib.error.HTTPError as e:
        headers = {k.lower(): v for k, v in (e.headers or {}).items()}
        policy = headers.get("ratelimit-policy", "")
        match = re.search(r"q=(\d+)", policy)
        q = int(match.group(1)) if match else None
        rem_req = headers.get("x-ratelimit-remaining-requests", "")
        rem_tok = headers.get("x-ratelimit-remaining-tokens", "")
        emit(
            {
                "ts": ts,
                "q": q,
                "policy": policy,
                "remaining_requests": int(rem_req) if rem_req.lstrip("-").isdigit() else None,
                "remaining_tokens": int(rem_tok) if rem_tok.lstrip("-").isdigit() else None,
                "http_status": e.code,
                "error": (e.read() or b"").decode("utf-8", "replace")[:200],
            }
        )
    except Exception as e:  # noqa: BLE001
        emit({"ts": ts, "q": None, "error": str(e)[:200]})


if __name__ == "__main__":
    main()
