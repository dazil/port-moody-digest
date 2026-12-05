"""Render data/ into a static site in dist/."""

import shutil
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from zoneinfo import ZoneInfo

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import DIST_DIR, STATIC_DIR, TEMPLATE_DIR, config, store

HOME_PER_SECTION = 12
SECTION_PAGE_LIMIT = 250
FEED_LIMIT = 60


def _prepare(item: dict, source: dict, tz: ZoneInfo) -> dict:
    published = datetime.fromisoformat(item["published"])
    return {**item, "source_name": source["name"], "source_home": source["homepage"],
            "dt": published, "local": published.astimezone(tz)}


def build_site() -> None:
    site = config.load_site()
    sources = config.load_sources()
    tz = ZoneInfo(site["timezone"])
    now = datetime.now(timezone.utc)
    by_id = {s["id"]: s for s in sources}
    status = store.load_state("status")

    # -- gather ---------------------------------------------------------------
    by_section: dict[str, list[dict]] = {}
    counts: dict[str, int] = {}
    for s in sources:
        if not s["enabled"] or s["type"] != "rss":
            continue
        items = [_prepare(i, s, tz) for i in store.load_items(s["id"])]
        counts[s["id"]] = len(items)
        by_section.setdefault(s["section"], []).extend(items)
    for items in by_section.values():
        items.sort(key=lambda i: (i["dt"], i["id"]), reverse=True)

    alerts = by_section.pop("alerts", [])

    meetings = []
    for m in store.load_meetings().values():
        start = datetime.fromisoformat(m["start"])
        meetings.append({**m, "dt": start, "local": start.astimezone(tz)})
    meetings.sort(key=lambda m: m["dt"])
    cutoff = now - timedelta(hours=4)          # keep tonight's meeting listed while it runs
    upcoming = [m for m in meetings if m["dt"] >= cutoff]
    past = [m for m in reversed(meetings) if m["dt"] < cutoff]
    meeting_source = next((s for s in sources if s["type"] == "escribe" and s["enabled"]), None)

    sections = [{**sec, "entries": by_section.get(sec["id"], [])} for sec in site["sections"]]

    # -- render ---------------------------------------------------------------
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR),
                      autoescape=select_autoescape(["html", "xml"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["day"] = lambda d: f"{d:%a} {d:%b} {d.day}, {d.year}"
    env.filters["time"] = lambda d: f"{d:%I:%M %p}".lstrip("0").lower()
    env.filters["rfc822"] = format_datetime

    common = {"site": site, "now": now.astimezone(tz), "sections": sections}

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    shutil.copytree(STATIC_DIR, DIST_DIR / "static")

    def render(template: str, out: str, **ctx) -> None:
        path = DIST_DIR / out
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(env.get_template(template).render(**common, **ctx), encoding="utf-8")

    render("index.html", "index.html", root="", alerts=alerts, upcoming=upcoming[:6],
           per_section=HOME_PER_SECTION, meeting_source=meeting_source)
    for sec in sections:
        render("section.html", f"{sec['id']}/index.html", root="../", section=sec,
               limit=SECTION_PAGE_LIMIT)
    render("meetings.html", "meetings/index.html", root="../", upcoming=upcoming, past=past,
           meeting_source=meeting_source)
    render("sources.html", "sources/index.html", root="../", sources=sources, counts=counts,
           status=status, meeting_count=len(meetings))
    render("about.html", "about/index.html", root="../")

    feed_items = sorted((i for sec in sections for i in sec["entries"]),
                        key=lambda i: (i["dt"], i["id"]), reverse=True)[:FEED_LIMIT]
    render("feed.xml", "feed.xml", root="", feed_items=feed_items, by_id=by_id)

    total = sum(len(sec["entries"]) for sec in sections)
    print(f"built dist/: {total} items, {len(meetings)} meetings, {len(alerts)} alerts")
