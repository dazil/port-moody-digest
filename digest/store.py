"""Flat JSON files in data/, written deterministically so git diffs stay small.

The commit history of data/ is the audit trail: every headline the site has
ever shown, when it was first seen, and where it came from.
"""

import hashlib
import json
from pathlib import Path

from . import DATA_DIR


def item_id(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]


def _read(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.write_text(text, encoding="utf-8")


def load_items(source_id: str) -> list[dict]:
    return _read(DATA_DIR / "items" / f"{source_id}.json", [])


def save_items(source_id: str, items: list[dict]) -> None:
    items = sorted(items, key=lambda i: (i["published"], i["id"]), reverse=True)
    _write(DATA_DIR / "items" / f"{source_id}.json", items)


def merge_items(existing: list[dict], fresh: list[dict]) -> tuple[list[dict], int]:
    """Add fresh items to existing ones. Returns (merged, number_new).

    An item keeps its original first_seen and published time; a changed
    headline is recorded and the earlier one kept in previous_titles.
    """
    by_id = {i["id"]: i for i in existing}
    new = 0
    for item in fresh:
        old = by_id.get(item["id"])
        if old is None:
            by_id[item["id"]] = item
            new += 1
            continue
        if item["title"] != old["title"]:
            old.setdefault("previous_titles", []).append(old["title"])
            old["title"] = item["title"]
        if item.get("author") and not old.get("author"):
            old["author"] = item["author"]
    return list(by_id.values()), new


def load_meetings() -> dict:
    return _read(DATA_DIR / "meetings.json", {})


def save_meetings(meetings: dict) -> None:
    _write(DATA_DIR / "meetings.json", meetings)


def load_detail(meeting_id: str) -> dict:
    return _read(DATA_DIR / "meetings" / f"{meeting_id}.json", {})


def save_detail(meeting_id: str, detail: dict) -> None:
    _write(DATA_DIR / "meetings" / f"{meeting_id}.json", detail)


def load_events(source_id: str) -> list[dict]:
    return _read(DATA_DIR / "events" / f"{source_id}.json", [])


def save_events(source_id: str, events: list[dict]) -> None:
    _write(DATA_DIR / "events" / f"{source_id}.json", sorted(events, key=lambda e: (e["start"], e["id"])))


def load_state(name: str) -> dict:
    return _read(DATA_DIR / "state" / f"{name}.json", {})


def save_state(name: str, data: dict) -> None:
    _write(DATA_DIR / "state" / f"{name}.json", data)
