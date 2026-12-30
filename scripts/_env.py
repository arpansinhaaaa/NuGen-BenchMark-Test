"""Shared helpers for the NuGen DevRel Expert scripts.

Loads .env.local from the repo root, provides a small stdlib HTTP client for
the Nugen API, and helpers to persist IDs and append to BUILD_LOG.md.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = REPO_ROOT / ".env.local"
BUILD_LOG = REPO_ROOT / "BUILD_LOG.md"
API_BASE = os.environ.get("NUGEN_API_BASE", "https://api.nugen.in")
USER_AGENT = "nugen-devrel-expert/1.0"
IST = timezone(timedelta(hours=5, minutes=30))


def load_env(path: Path = ENV_FILE) -> None:
    """Load KEY=VALUE lines from .env.local without overriding existing env vars."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_env(name: str, default: str = "") -> str:
    load_env()
    return os.environ.get(name, default).strip()


def require_api_key() -> str:
    key = get_env("NUGEN_API_KEY")
    if not key:
        sys.exit(
            "NUGEN_API_KEY is not set. Paste your key into .env.local on the "
            "NUGEN_API_KEY= line, then rerun this script."
        )
    return key


def set_env_value(name: str, value: str, path: Path = ENV_FILE) -> None:
    """Update or append NAME=value in .env.local without touching other lines."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    replaced = False
    out = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            key = stripped.split("=", 1)[0].strip()
            if key == name:
                out.append(f"{name}={value}")
                replaced = True
                continue
        out.append(line)
    if not replaced:
        out.append(f"{name}={value}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    os.environ[name] = value


class ApiError(RuntimeError):
    def __init__(self, status: int, body: str, method: str, url: str):
        self.status = status
        self.body = body
        self.method = method
        self.url = url
        super().__init__(f"{method} {url} -> HTTP {status}: {body}")


def _encode_multipart(fields, files):
    """Build a multipart/form-data body.

    fields: list of (name, value)
    files: list of (name, filename, bytes, content_type)
    """
    boundary = f"----nugen-{uuid.uuid4().hex}"
    parts = []
    for name, value in fields:
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )
    for name, filename, content, content_type in files:
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n"
            ).encode("utf-8")
            + content
            + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def api_request(
    method: str,
    path: str,
    *,
    json_body=None,
    fields=None,
    files=None,
    params=None,
    timeout: int = 180,
    retry: bool = True,
):
    """Call the Nugen API.

    Prints the exact HTTP status and response body on failure. Retries once on
    transient failures (429, 5xx, network errors). Raises ApiError otherwise.
    """
    key = require_api_key()
    url = API_BASE.rstrip("/") + path
    if params:
        clean = {k: v for k, v in params.items() if v is not None}
        if clean:
            url += "?" + urllib.parse.urlencode(clean)

    headers = {
        "Authorization": f"Bearer {key}",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    data = None
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif files is not None or fields is not None:
        data, content_type = _encode_multipart(fields or [], files or [])
        headers["Content-Type"] = content_type

    attempts = 2 if retry else 1
    last_error = None
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                if not raw:
                    return {}
                try:
                    return json.loads(raw)
                except json.JSONDecodeError:
                    return {"raw": raw}
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            print(f"[error] {method.upper()} {url} -> HTTP {exc.code}")
            print(f"[error] response body: {body}")
            last_error = ApiError(exc.code, body, method.upper(), url)
            transient = exc.code == 429 or 500 <= exc.code < 600
            if attempt < attempts and transient:
                print(f"[retry] transient HTTP {exc.code}; retrying once in 3s...")
                time.sleep(3)
                continue
            raise last_error
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"[error] {method.upper()} {url} -> network error: {exc}")
            last_error = ApiError(0, str(exc), method.upper(), url)
            if attempt < attempts:
                print("[retry] network error; retrying once in 3s...")
                time.sleep(3)
                continue
            raise last_error
    raise last_error


def now_ist() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")


def append_build_log(
    job: str,
    action: str,
    ids: str = "-",
    status: str = "-",
    duration: str = "-",
    notes: str = "-",
) -> None:
    line = f"- {now_ist()} | {job} | {action} | {ids} | {status} | {duration} | {notes}\n"
    with BUILD_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line)


def print_next(step: str) -> None:
    print(f"\nNext: {step}")
