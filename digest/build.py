"""Render data/ into a static site in dist/."""

import shutil
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from zoneinfo import ZoneInfo

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import DIST_DIR, STATIC_DIR, TEMPLATE_DIR, ai, config, store

HOME_PER_SECTION = 12
SECTION_PAGE_LIMIT = 250
FEED_LIMIT = 60


def _prepare(item: dict, source: dict, tz: ZoneInfo) -> dict:
    published = datetime.fromisoformat(item["published"])
    return {**item, "source_name": source["name"], "source_home": source["homepage"],
            "dt": published, "local": published.astimezone(tz)}


def _meeting_view(m: dict, tz: ZoneInfo, cutoff: datetime, video_base: str) -> dict:
    """A meeting plus everything its page shows. Summaries that failed a check are left out."""
    detail = store.load_detail(m["id"])
    start = datetime.fromisoformat(m["start"])
    preview = detail.get("preview", {})
    video_file = detail.get("video_file") if video_base else None

    entries = []
    for item in detail.get("items", []):
        written = preview.get("items", {}).get(item["key"])
        entries.append({
            **item,
            "substantive": ai.is_substantive(item),
            "ai": written if written and written["ok"] else None,
            "video_url": f"{video_base}{video_file}#t={item['video_start']}"
                         if video_file and item.get("video_start") else None,
        })
    by_key = {e["key"]: e for e in entries}

    decided = detail.get("decisions", {}).get("items", {})
    decisions = []
    for key, h in detail.get("highlights", {}).items():
        if key not in by_key:
            continue
        d = decided.get(key)
        ok = bool(d and d["ok"])
        decisions.append({"key": key, "title": h["title"], "text": d["decision"] if ok else None,
                          "evidence": d["evidence"] if ok else []})
    order = {e["key"]: n for n, e in enumerate(entries)}
    decisions.sort(key=lambda d: order[d["key"]])

    return {
        **m, "dt": start, "local": start.astimezone(tz), "past": start < cutoff,
        "entries": entries,
        "item_count": sum(e["substantive"] for e in entries),
        "has_ai": any(e["ai"] for e in entries),
        "overview": preview.get("overview") if preview.get("overview_ok") else None,
        "key_items": [e for e in entries if e["ai"] and e["ai"]["importance"] == "high"],
        # Without summaries, items that come with a staff report stand in as the notable ones.
        "notable": [e for e in entries if e["recommendations"] and e["attachments"]],
        "decisions": decisions,
        "highlights_url": detail.get("highlights_url"),
        "video_url": video_base + video_file if video_file else None,
    }


def gather(now: datetime | None = None) -> dict:
    """Everything the templates need, read from config/ and data/."""
    site = config.load_site()
    sources = config.load_sources()
    tz = ZoneInfo(site["timezone"])
    now = now or datetime.now(timezone.utc)
    by_id = {s["id"]: s for s in sources}
    status = store.load_state("status")

    by_section: dict[str, list[dict]] = {}
    counts: dict[str, int] = {}
    for s in sources:
        if not s["enabled"] or s["type"] not in ("rss", "sd43"):
            continue
        items = [_prepare(i, s, tz) for i in store.load_items(s["id"])]
        counts[s["id"]] = len(items)
        by_section.setdefault(s["section"], []).extend(items)
    for items in by_section.values():
        items.sort(key=lambda i: (i["dt"], i["id"]), reverse=True)

    alerts = by_section.pop("alerts", [])

    cutoff = now - timedelta(hours=4)          # keep tonight's meeting listed while it runs
    video_base = site.get("meetings", {}).get("video_base", "")
    meetings = [_meeting_view(m, tz, cutoff, video_base) for m in store.load_meetings().values()]
    meetings.sort(key=lambda m: m["dt"])
    upcoming = [m for m in meetings if not m["past"]]
    past = [m for m in reversed(meetings) if m["past"]]
    meeting_source = next((s for s in sources if s["type"] == "escribe" and s["enabled"]), None)

    sections = [{**sec, "entries": by_section.get(sec["id"], [])} for sec in site["sections"]]

    # Events: organizers' listings plus council meetings, from today on, grouped by day.
    today = now.astimezone(tz).date()
    events = []
    for s in sources:
        if s["enabled"] and s["type"] == "events":
            counts[s["id"]] = len(store.load_events(s["id"]))
            for e in store.load_events(s["id"]):
                start = datetime.fromisoformat(e["start"])
                day = start.astimezone(tz).date() if not e["all_day"] else start.date()
                last = datetime.fromisoformat(e["end"]).date() if e["all_day"] and e["end"] else day
                if last >= today:
                    events.append({**e, "day": max(day, today), "time": None if e["all_day"] else start.astimezone(tz),
                                   "source_name": s["name"], "internal": False})
    for m in upcoming:
        events.append({"title": m["name"], "url": f"meetings/{m['id']}/index.html", "day": m["local"].date(),
                       "time": m["local"], "tags": ["City Hall"], "source_name": "City of Port Moody",
                       "internal": True})
    events.sort(key=lambda e: (e["day"], e["time"] is None, e["time"] or now, e["title"]))
    event_days = []
    for e in events:
        if not event_days or event_days[-1]["day"] != e["day"]:
            event_days.append({"day": e["day"], "events": []})
        event_days[-1]["events"].append(e)
    whats_on = next((i for i in by_section.get("news", []) if i["title"].lower().startswith(("what’s on", "what's on"))), None)

    return {"site": site, "sources": sources, "tz": tz, "now": now, "by_id": by_id, "status": status,
            "counts": counts, "alerts": alerts, "meetings": meetings, "upcoming": upcoming, "past": past,
            "meeting_source": meeting_source, "sections": sections, "event_days": event_days,
            "whats_on": whats_on}


def contact_link(site: dict, prefix: str) -> str:
    """The contact page if the form is set up, otherwise the fallback address."""
    if (site.get("contact_form") or {}).get("access_key"):
        return f"{prefix}contact/index.html"
    return site["owner"].get("contact_url") or ""


def template_env() -> Environment:
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR),
                      autoescape=select_autoescape(["html", "xml"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["day"] = lambda d: f"{d:%a} {d:%b} {d.day}, {d.year}"
    env.filters["longday"] = lambda d: f"{d:%A}, {d:%B} {d.day}"
    env.filters["time"] = lambda d: f"{d:%I:%M %p}".lstrip("0").lower()
    env.filters["rfc822"] = format_datetime
    return env


def build_site() -> None:
    data = gather()
    site, sources, sections = data["site"], data["sources"], data["sections"]
    meetings, upcoming, past = data["meetings"], data["upcoming"], data["past"]
    event_days, whats_on = data["event_days"], data["whats_on"]
    env = template_env()

    common = {"site": site, "now": data["now"].astimezone(data["tz"]), "sections": sections}

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    shutil.copytree(STATIC_DIR, DIST_DIR / "static")

    def render(template: str, out: str, **ctx) -> None:
        path = DIST_DIR / out
        path.parent.mkdir(parents=True, exist_ok=True)
        ctx["contact"] = contact_link(site, ctx["root"])
        path.write_text(env.get_template(template).render(**common, **ctx), encoding="utf-8")

    render("events.html", "events/index.html", root="../", event_days=event_days, whats_on=whats_on,
           event_sources=[s for s in sources if s["type"] == "events"])
    render("index.html", "index.html", root="", alerts=data["alerts"], upcoming=upcoming[:5],
           event_days=event_days[:3], whats_on=whats_on,
           recent=past[:4], per_section=HOME_PER_SECTION,
           next_meeting=next((m for m in upcoming if m["entries"]), upcoming[0] if upcoming else None),
           last_decided=next((m for m in past if m["decisions"]), None))
    for m in meetings:
        render("meeting.html", f"meetings/{m['id']}/index.html", root="../../", m=m)
    for sec in sections:
        render("section.html", f"{sec['id']}/index.html", root="../", section=sec,
               limit=SECTION_PAGE_LIMIT)
    render("meetings.html", "meetings/index.html", root="../", upcoming=upcoming, past=past,
           meeting_source=data["meeting_source"])
    render("sources.html", "sources/index.html", root="../", sources=sources, counts=data["counts"],
           status=data["status"], meeting_count=len(meetings))
    if site.get("newsletter", {}).get("username"):
        render("subscribe.html", "subscribe/index.html", root="../")
    if (site.get("contact_form") or {}).get("access_key"):
        render("contact.html", "contact/index.html", root="../")
        render("thanks.html", "contact/thanks/index.html", root="../../")
    render("about.html", "about/index.html", root="../")

    feed_items = sorted((i for sec in sections for i in sec["entries"]),
                        key=lambda i: (i["dt"], i["id"]), reverse=True)[:FEED_LIMIT]
    render("feed.xml", "feed.xml", root="", feed_items=feed_items, by_id=data["by_id"])

    total = sum(len(sec["entries"]) for sec in sections)
    print(f"built dist/: {total} items, {len(meetings)} meetings, {len(data['alerts'])} alerts")
