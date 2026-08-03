"""Shared, dependency-free helpers for the HOG outreach scripts."""

from __future__ import annotations

import csv
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]


def load_env(path: Path = ROOT / ".env") -> dict[str, str]:
    """Load a small .env file without adding a third-party dependency."""
    values: dict[str, str] = {}
    if path.exists():
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            values[key.strip()] = value
    values.update({key: value for key, value in os.environ.items() if key in values or key.isupper()})
    return values


def env(values: dict[str, str], key: str, default: str = "") -> str:
    return values.get(key, default).strip()


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: Iterable[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def domain(value: str) -> str:
    return value.strip().lower().split("@")[-1].removeprefix("www.")


def email(value: str) -> str:
    return value.strip().lower()


def suppressed(address: str, rows: list[dict[str, str]]) -> str | None:
    address = email(address)
    address_domain = domain(address)
    for row in rows:
        value = email(row.get("value", ""))
        scope = row.get("scope", "").strip().lower()
        if (scope == "email" and value == address) or (scope == "domain" and value == address_domain):
            return row.get("reason", "suppressed") or "suppressed"
    return None


def safe_repo_path(relative: str) -> Path:
    candidate = (ROOT / relative).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError(f"path is outside the repository: {relative}") from exc
    return candidate


def parse_draft(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    header_text, separator, body = text.partition("\n\n")
    if not separator:
        raise ValueError("draft must contain headers, a blank line, and a body")
    headers: dict[str, str] = {}
    for line in header_text.splitlines():
        if ":" not in line:
            raise ValueError(f"invalid draft header in {path.name}")
        key, value = line.split(":", 1)
        headers[key.strip().upper()] = value.strip()
    return headers, body.strip()


def dated_audit(path: Path) -> bool:
    if not path.exists() or not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    return bool(text.strip()) and bool(re.search(r"\b20\d{2}-\d{2}-\d{2}\b", text))


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
