"""School District 43 news → headline records.

The district's news page has no feed. It fills its list from a public JSON
search service, which is what this reads. The service is undocumented and may
change; if it does, the source shows as unreachable until this is updated.
"""

import json
from datetime import datetime, timezone
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from .. import store


def parse(payload: dict, source: dict, now: datetime) -> list[dict]:
    if not payload.get("IsSuccess") or not payload.get("Result", {}).get("Items"):
        # The page always has news, so an empty answer means the service changed.
        raise ValueError("SD43 news service returned no items")
    items = []
    for entry in payload["Result"]["Items"]:
        title = " ".join((entry.get("Title") or "").split())
        path = (entry.get("Url") or "").replace("/{s}", "").replace("{s}", "")
        if not title or not path:
            continue
        url = urljoin(source["homepage"], path)
        if not url.startswith(("http://", "https://")):
            continue
        try:                            # e.g. "2612211600": Dec 21, 2026, 16:00 UTC
            published = datetime.strptime(entry.get("PromStartUtc") or "", "%y%m%d%H%M").replace(tzinfo=timezone.utc)
        except ValueError:
            published = None
        items.append({
            "id": store.item_id(url), "source": source["id"], "title": title, "url": url, "author": None,
            "published": (published or now).isoformat(timespec="seconds"),
            "date_from_source": published is not None,
            "first_seen": now.isoformat(timespec="seconds"),
        })
    return items


def fetch(fetcher, source: dict, tz: ZoneInfo, now: datetime) -> list[dict]:
    query = {"SiteId": source["site_id"], "Page": 1, "PageSize": 24}
    payload = fetcher.post_form(source["url"], {"Path": "Search/Newsfeed", "Args": json.dumps(query)})
    return parse(payload, source, now)
