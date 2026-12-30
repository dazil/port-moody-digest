"""Event listings scraped from organizations' own calendar pages.

Each parser is specific to one site's markup and returns only what a calendar
needs: title, when, and a link back to the organizer's page.
"""

import html
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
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


def _link(url: str) -> str | None:
    return url if (url or "").startswith(("http://", "https://")) else None


def parse_tribe(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """The Events Calendar, a common WordPress plugin, through its public JSON listing.

    Optional per-source filters: exclude_categories, and exclude_venues for events
    that another source already lists.
    """
    skip_categories = set(source.get("exclude_categories", []))
    skip_venues = set(source.get("exclude_venues", []))
    events = []
    for e in json.loads(page)["events"]:
        tags = [html.unescape(c["name"]) for c in e.get("categories") or []]
        venue = e.get("venue") if isinstance(e.get("venue"), dict) else {}
        title, url = " ".join(html.unescape(e.get("title") or "").split()), _link(e.get("url"))
        if not title or not url or skip_categories & set(tags) or html.unescape(venue.get("venue") or "") in skip_venues:
            continue
        # Local times: the site's UTC fields have been seen to use an outdated offset.
        start, end = (datetime.fromisoformat(e[k]).replace(tzinfo=tz) for k in ("start_date", "end_date"))
        if e.get("all_day"):
            start, end = start.date(), end.date()
        events.append(_event(source, title, url, start, end))
    return events


def parse_ldjson(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """schema.org Event blocks embedded in a calendar page."""
    events = []
    for script in BeautifulSoup(page, "html.parser").find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.get_text(), strict=False)
        except ValueError:
            continue
        for e in data if isinstance(data, list) else [data]:
            if not isinstance(e, dict) or not str(e.get("@type", "")).endswith("Event"):
                continue
            title, url = " ".join(html.unescape(e.get("name") or "").split()), _link(e.get("url"))
            try:
                start = datetime.fromisoformat(e["startDate"])
            except (KeyError, TypeError, ValueError):
                continue
            start = start.astimezone(tz) if start.tzinfo else start.replace(tzinfo=tz)
            if start.hour == start.minute == 0:      # midnight is how these pages mark an all-day event
                start = start.date()
            if title and url:
                events.append(_event(source, title, url, start))
    return events


_MDY = re.compile(r"\b([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b(?:,?\s+(\d{4}))?")


def parse_cards(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """A plain list of cards, each with a title and a date like "January 16 @ 7:30 pm".

    The source's select block gives CSS selectors for card, title and date. Cards
    whose title contains one of exclude_titles are dropped.
    """
    select = source["select"]
    skip = [t.lower() for t in source.get("exclude_titles", [])]
    events = []
    for card in BeautifulSoup(page, "html.parser").select(select["card"]):
        heading = card.select_one(select["title"])
        title = " ".join(heading.get_text().split()) if heading else ""
        if not title or any(t in title.lower() for t in skip):
            continue
        when = " ".join(d.get_text(" ", strip=True) for d in card.select(select["date"]))
        days = []
        try:
            for month, day, year in _MDY.findall(when):
                if month.lower() not in _MONTHS:
                    continue
                number = _MONTHS[month.lower()]
                # Upcoming listings often leave out the year; an earlier month means next year.
                guess = today.year + (1 if number < today.month - 1 else 0)
                found = date(int(year) if year else guess, number, int(day))
                if days and found < days[0] and not year:
                    found = found.replace(year=found.year + 1)
                days.append(found)
        except ValueError:
            continue
        if not days:
            continue
        clock = [_clock(m) for m in _TIME.finditer(when)]
        start, end = days[0], days[-1] if days[-1] > days[0] else None
        if clock and end is None:
            start = datetime(start.year, start.month, start.day, *clock[0], tzinfo=tz)
            end = start.replace(hour=clock[1][0], minute=clock[1][1]) if len(clock) > 1 else None
        link = card if card.name == "a" else card.find("a", href=True)
        url = _link(urljoin(source["url"], link["href"])) if link else None
        events.append(_event(source, title, url or source["url"], start, end))
    return events


def parse_civicplus(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """CivicPlus city websites: the calendar's RSS feed, which carries event dates and times in its own tags."""
    skip = [t.lower() for t in source.get("exclude_titles", [])]
    events = []
    for item in ET.fromstring(page.encode("utf-8")).iter("item"):
        field = {child.tag.split("}")[-1]: (child.text or "").strip() for child in item}
        title, url = " ".join(html.unescape(field.get("title", "")).split()), _link(field.get("link"))
        if not title or not url or any(t in title.lower() for t in skip):
            continue
        try:
            days = [date(int(y), _MONTHS[m.lower()], int(d)) for m, d, y in _MDY.findall(field.get("EventDates", "")) if y]
        except (KeyError, ValueError):
            continue
        if not days:
            continue
        clock = [_clock(m) for m in _TIME.finditer(field.get("EventTimes", ""))]
        start, end = days[0], days[-1] if days[-1] > days[0] else None
        if clock and end is None:
            start = datetime(start.year, start.month, start.day, *clock[0], tzinfo=tz)
            end = start.replace(hour=clock[1][0], minute=clock[1][1]) if len(clock) > 1 else None
        events.append(_event(source, title, url, start, end))
    return events


def parse_libnet(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """Libraries on Communico (libnet.info): JSON. Keeps only titles listed once, leaving out weekly programs."""
    listed = [e for e in json.loads(page) if str(e.get("private_event")) != "1"]
    times = Counter(" ".join(e["title"].split()) for e in listed)
    events = []
    for e in listed:
        title, url = " ".join(html.unescape(e["title"]).split()), _link(e.get("url"))
        if not url or times[" ".join(e["title"].split())] > 1 or e.get("changed") or "virtual" in e.get("library", "").lower():
            continue
        start, end = (datetime.fromisoformat(e[k]).replace(tzinfo=tz) for k in ("event_start", "event_end"))
        events.append(_event(source, title, url, start, end, [a.strip() for a in (e.get("ages") or "").split(",") if a.strip()]))
    return events


_SEASON = re.compile(r"([A-Z][\w' ]+? Market) runs every (\w+day)\b.{0,120}?from (\w+ \d+\w*,? \d{4}) to (\w+ \d+\w*,? \d{4})")


def parse_market(page: str, source: dict, tz: ZoneInfo, today: date) -> list[dict]:
    """A farmers market that states its season in a sentence: "X Market runs every Sunday from ... to ...".

    hours maps each weekday to opening and closing times; match picks which market to list.
    """
    text = " ".join(BeautifulSoup(page, "html.parser").get_text(" ").split())
    events = []
    for name, weekday, first, last in _SEASON.findall(text):
        if source["match"] not in name or weekday not in source["hours"]:
            continue
        (m1, d1, y1), (m2, d2, y2) = _MDY.search(first).groups(), _MDY.search(last).groups()
        day, stop = date(int(y1), _MONTHS[m1.lower()], int(d1)), date(int(y2), _MONTHS[m2.lower()], int(d2))
        opens, closes = (datetime.strptime(t, "%H:%M").time() for t in source["hours"][weekday])
        title = name[name.rindex(source["match"]):]
        while day <= stop:
            if day >= today and f"{day:%A}" == weekday:
                events.append(_event(source, title, source["homepage"], datetime.combine(day, opens, tz), datetime.combine(day, closes, tz)))
            day += timedelta(days=1)
    return events


PARSERS = {"civicplus": parse_civicplus, "libnet": parse_libnet, "market": parse_market, "cards": parse_cards, "pmpl": parse_pmpl, "pomoarts": parse_pomoarts, "tribe": parse_tribe, "ldjson": parse_ldjson}


def fetch(fetcher, source: dict, tz: ZoneInfo, now: datetime) -> list[dict]:
    parser = PARSERS[source["parser"]]
    today = now.astimezone(tz).date()
    events, seen = [], set()
    for n in range(source.get("pages", 1)):
        url = source["url"].replace("{today}", today.isoformat()) + (f"?page={n}" if n else "")
        page = fetcher.get(url, conditional=False).decode("utf-8", "replace")
        fresh = [e for e in parser(page, source, tz, today) if e["id"] not in seen]
        if not fresh:
            break
        seen.update(e["id"] for e in fresh)
        events += fresh
    horizon = (today - timedelta(days=1)).isoformat()
    return [e for e in events if (e["end"] or e["start"]) >= horizon]
