"""RSS/Atom feeds → headline records.

Only the headline, byline, date and link are kept. The feed's description is
read to decide whether a regional item mentions the municipality, then
discarded: article text is never stored.
"""

import calendar
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import feedparser
from dateutil import parser as dateparser

from .. import store

_TAGS = re.compile(r"<[^>]+>")


def keyword_pattern(keywords: list[str]) -> re.Pattern:
    return re.compile(r"(?<!\w)(" + "|".join(re.escape(k) for k in keywords) + r")(?!\w)",
                      re.IGNORECASE)


def parse_date(entry, tz: ZoneInfo) -> datetime | None:
    for key in ("published_parsed", "updated_parsed"):
        if entry.get(key):
            return datetime.fromtimestamp(calendar.timegm(entry[key]), tz=timezone.utc)
    for key in ("published", "updated"):
        raw = entry.get(key)
        if not raw:
            continue
        try:
            dt = dateparser.parse(raw)
        except (ValueError, OverflowError):
            continue
        if dt.tzinfo is None:           # e.g. the City's "Fri, 04 December 2026 12:00:00"
            dt = dt.replace(tzinfo=tz)
        return dt.astimezone(timezone.utc)
    return None


def _byline(raw: str) -> str | None:
    """A person's or desk's name. Feeds that put an email address here get no byline."""
    name = " ".join(raw.split())
    return None if not name or "@" in name else name


def parse(content: bytes, source: dict, keywords: list[str], tz: ZoneInfo,
          now: datetime) -> list[dict]:
    feed = feedparser.parse(content)
    if feed.bozo and not feed.entries:
        raise ValueError(f"unparseable feed: {feed.bozo_exception}")

    pattern = keyword_pattern(keywords) if source["filter"] == "keywords" else None
    excluded = [t.lower() for t in source.get("exclude_titles", [])]
    items = []
    for entry in feed.entries:
        title = " ".join(_TAGS.sub("", entry.get("title", "")).split())
        url = entry.get("link", "").strip()
        if not title or not url.startswith(("http://", "https://")):
            continue
        if any(x in title.lower() for x in excluded):
            continue
        if pattern:
            haystack = title + " " + _TAGS.sub(" ", entry.get("summary", ""))
            if not pattern.search(haystack):
                continue
        published = parse_date(entry, tz)
        items.append({
            "id": store.item_id(url),
            "source": source["id"],
            "title": title,
            "url": url,
            "author": _byline(entry.get("author", "")),
            "published": (published or now).isoformat(timespec="seconds"),
            "date_from_source": published is not None,
            "first_seen": now.isoformat(timespec="seconds"),
        })
    return items
