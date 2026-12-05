"""Event listings scraped from organizations' own calendar pages.

Each parser is specific to one site's markup and returns only what a calendar
needs: title, when, and a link back to the organizer's page.
"""

import re
from datetime import date, datetime, timedelta
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from .. import store

_MONTHS = {m: n for n, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_TIME = re.compile(r"(\d{1,2}):(\d{2})\s*([ap]m)", re.I)
_DMY = re.compile(r"(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s+(\d{4})")


def _clock(match) -> tuple[int, int]:
    hour = int(match.group(1)) % 12 + (12 if match.group(3).lower() == "pm" else 0)
    return hour, int(match.group(2))


def _event(source: dict, title: str, url: str, start, end=None, tags=()) -> dict:
    return {"id": store.item_id(f"{source['id']}|{title}|{start.isoformat()}"),
            "source": source["id"], "title": title, "url": url,
            "start": start.isoformat(), "end": end.isoformat() if end else None,
            "all_day": not isinstance(start, datetime), "tags": list(tags)}


def parse_pmpl(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """Port Moody Public Library: cards with a day number, month, and a time range, no year."""
    soup = BeautifulSoup(page, "html.parser")
    events = []
    for heading in soup.select("h1.title"):
        card = heading.find_parent("div", class_="col-span-2")
        if card is None:
            continue
        numbers = [s.get_text(strip=True) for s in card.select("p span")]
        if len(numbers) < 2 or not numbers[0].isdigit() or numbers[1][:3].lower() not in _MONTHS:
            continue
        day, month = int(numbers[0]), _MONTHS[numbers[1][:3].lower()]
        # The listing only shows upcoming events, so a month earlier than now means next year.
        year = today.year + (1 if month < today.month - 1 else 0)
        times = _TIME.findall(card.get_text(" "))
        tags = [t.get_text(strip=True) for t in card.select("span.rounded-lg")]
        label = card.select_one(".pmpl-event-label-box")
        if label:
            tags.append(label.get_text(strip=True))
        try:
            if times:
                clock = [_clock(m) for m in _TIME.finditer(card.get_text(" "))]
                start = datetime(year, month, day, *clock[0], tzinfo=tz)
                end = datetime(year, month, day, *clock[1], tzinfo=tz) if len(clock) > 1 else None
            else:
                start, end = date(year, month, day), None
        except ValueError:
            continue
        events.append(_event(source, " ".join(heading.get_text().split()), source["url"], start, end, tags))
    return events


def parse_pomoarts(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """PoMoArts: current events are 'category-collection-item' cards with a visible date block."""
    soup = BeautifulSoup(page, "html.parser")
    events = []
    for card in soup.select(".category-collection-item"):
        link, heading = card.find("a", href=True), card.find(["h2", "h3", "h4"])
        if link is None or heading is None:
            continue
        shown = [d for d in card.select(".single-day-event-date, .multi-day-event-date")
                 if "w-condition-invisible" not in d.get("class", [])]
        found = _DMY.findall(" ".join(d.get_text(" ", strip=True) for d in shown))
        try:
            days = [date(int(y), _MONTHS[m.lower()], int(d)) for d, m, y in found if m.lower() in _MONTHS]
        except ValueError:
            continue
        if not days:
            continue
        tag = card.select_one(".tag-text")
        events.append(_event(source, " ".join(heading.get_text().split()), urljoin(source["url"], link["href"]),
                             days[0], days[-1] if len(days) > 1 else None,
                             [tag.get_text(strip=True)] if tag else []))
    return events


PARSERS = {"pmpl": parse_pmpl, "pomoarts": parse_pomoarts}


def fetch(fetcher, source: dict, tz: ZoneInfo, now: datetime) -> list[dict]:
    parser = PARSERS[source["parser"]]
    today = now.astimezone(tz).date()
    events, seen = [], set()
    for n in range(source.get("pages", 1)):
        url = source["url"] + (f"?page={n}" if n else "")
        page = fetcher.get(url, conditional=False).decode("utf-8", "replace")
        fresh = [e for e in parser(page, source, tz, today) if e["id"] not in seen]
        if not fresh:
            break
        seen.update(e["id"] for e in fresh)
        events += fresh
    horizon = (today - timedelta(days=1)).isoformat()
    return [e for e in events if (e["end"] or e["start"]) >= horizon]
