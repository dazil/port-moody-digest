"""Render data/ into a static site in dist/."""

import re
import shutil
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from zoneinfo import ZoneInfo

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import DIST_DIR, STATIC_DIR, TEMPLATE_DIR, ai, config, discover, search, store

HOME_PER_SECTION = {"news": 6, "city": 4}      # other sections get HOME_SMALL
HOME_SMALL = 3
HOME_PER_SOURCE = 2         # in the small sections, so one busy source cannot fill them
HOME_MAX_AGE = timedelta(days=60)
HOME_EVENTS = 5
HOME_NEARBY_EVENTS = 2      # of those, at most this many from outside the municipality
WHATS_ON = ("what’s on", "what's on")
HOME_DECISIONS = 4
SECTION_PAGE_LIMIT = 250
FEED_LIMIT = 60


def _prepare(item: dict, source: dict, tz: ZoneInfo) -> dict:
    published = datetime.fromisoformat(item["published"])
    return {**item, "source_name": source["name"], "source_home": source["homepage"],
            "dt": published, "local": published.astimezone(tz)}


def _short(text: str, limit: int = 190) -> str:
    """Whole sentences from the start of text, as many as fit in limit (at least one)."""
    sentences = re.split(r"(?<=[.!?])(?<!\bSt\.)(?<!\bNo\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)\s+(?=[A-Z])", text)
    out = sentences[0]
    for s in sentences[1:]:
        if len(out) + len(s) + 1 > limit:
            break
        out += " " + s
    return out


def home_decisions(past: list[dict], now: datetime) -> list[dict]:
    """Recent decisions worth leading with: newest meeting first, most important first.

    Ceremonial and routine items (no staff recommendation, or rated low) stay on the meeting page.
    """
    rank = {"high": 0, "medium": 1, None: 2}
    found = []
    for m in past:
        if m["dt"] < now - HOME_MAX_AGE:
            break
        entries = {e["key"]: e for e in m["entries"]}
        picks = []
        for d in m["decisions"]:
            entry = entries[d["key"]]
            importance = entry["ai"]["importance"] if entry["ai"] else None
            if d["text"] and entry["recommendations"] and importance in rank:
                picks.append((rank[importance], {"meeting": m, "key": d["key"], "text": _short(d["text"])}))
        found += [p for _, p in sorted(picks, key=lambda p: p[0])]
    return found[:HOME_DECISIONS]


def home_items(section: dict, now: datetime) -> list[dict]:
    """The few recent headlines a section shows on the home page."""
    limit = HOME_PER_SECTION.get(section["id"], HOME_SMALL)
    shown, per_source = [], {}
    for i in section["entries"]:
        if len(shown) == limit or i["dt"] < now - HOME_MAX_AGE:
            break
        if i["title"].lower().startswith(WHATS_ON):     # dated event round-ups; the events page links the latest
            continue
        per_source[i["source"]] = per_source.get(i["source"], 0) + 1
        if section["id"] in HOME_PER_SECTION or per_source[i["source"]] <= HOME_PER_SOURCE:
            shown.append(i)
    return shown


def home_events(event_days: list[dict]) -> list[dict]:
    """The next few events in date order, with only a couple from neighbouring towns."""
    shown, nearby = [], 0
    for day in event_days:
        for e in day["events"]:
            if e["nearby"]:
                if nearby == HOME_NEARBY_EVENTS:
                    continue
                nearby += 1
            shown.append({**e, "day": day["day"]})
            if len(shown) == HOME_EVENTS:
                return shown
    return shown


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
    marker = site.get("meetings", {}).get("closed_marker")
    for m in meetings:
        m["closed"] = bool(marker and marker in m["name"])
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
                                   "source_name": s["name"], "internal": False,
                                   "nearby": s.get("nearby", False)})
    for m in upcoming:
        if m["closed"]:
            continue
        events.append({"title": m["name"], "url": f"meetings/{m['id']}/index.html", "day": m["local"].date(),
                       "time": m["local"], "tags": ["City Hall"], "source_name": "City of Port Moody",
                       "internal": True, "nearby": False})
    events.sort(key=lambda e: (e["day"], e["time"] is None, e["time"] or now, e["title"]))
    event_days = []
    for e in events:
        if not event_days or event_days[-1]["day"] != e["day"]:
            event_days.append({"day": e["day"], "events": []})
        event_days[-1]["events"].append(e)
    whats_on = next((i for i in by_section.get("news", []) if i["title"].lower().startswith(WHATS_ON)), None)

    return {"site": site, "sources": sources, "tz": tz, "now": now, "by_id": by_id, "status": status,
            "counts": counts, "alerts": alerts, "meetings": meetings, "upcoming": upcoming, "past": past,
            "meeting_source": meeting_source, "sections": sections, "event_days": event_days,
            "whats_on": whats_on}


def contact_link(site: dict, prefix: str) -> str:
    """The contact page if the form is set up, otherwise the fallback address."""
    if (site.get("contact_form") or {}).get("access_key"):
        return f"{prefix}contact/index.html"
    return site["owner"].get("contact_url") or ""


def open_in_new_tab(html: str, base: str) -> str:
    """Make every link to another site open in a new tab. Links within the site are left alone."""
    def fix(match: re.Match) -> str:
        tag = match[0]
        if "target=" in tag or re.search(rf'href="{re.escape(base)}(?:[/"#?])', tag):
            return tag
        rel = "" if "rel=" in tag else ' rel="noopener"'
        return f'{tag[:-1]}{rel} target="_blank">'
    return re.sub(r'<a\s[^>]*?href="https?://[^>]*>', fix, html)


def template_env() -> Environment:
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR),
                      autoescape=select_autoescape(["html", "xml"], default=False),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["day"] = lambda d: f"{d:%a} {d:%b} {d.day}, {d.year}"
    env.filters["shortday"] = lambda d: f"{d:%b} {d.day}"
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

    services = config.load_services()
    rules = services["input"]
    for m in upcoming:
        if m["name"] in rules["meetings"] and not m["closed"]:
            m["input_deadline"] = m["local"] - timedelta(hours=rules["hours_before"])
    next_input = next((m for m in upcoming if m.get("input_deadline") and m["input_deadline"] > data["now"]), None)

    common = {"site": site, "services": services, "now": data["now"].astimezone(data["tz"]), "sections": sections}

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    shutil.copytree(STATIC_DIR, DIST_DIR / "static")

    base = site["base_url"].rstrip("/")
    listed = []             # pages offered to search engines

    def render(template: str, out: str, index: bool = True, **ctx) -> None:
        path = DIST_DIR / out
        ctx.update(canonical=discover.page_url(base, out), index=index)
        if index and out.endswith(".html"):
            listed.append(ctx["canonical"])
        path.parent.mkdir(parents=True, exist_ok=True)
        ctx["contact"] = contact_link(site, ctx["root"])
        text = env.get_template(template).render(**common, **ctx)
        path.write_text(open_in_new_tab(text, base) if out.endswith(".html") else text, encoding="utf-8")

    render("events.html", "events/index.html", root="../", event_days=event_days, whats_on=whats_on,
           event_sources=[s for s in sources if s["type"] == "events"])
    featured = site.get("meetings", {}).get("featured", [])
    public = [m for m in upcoming if not m["closed"]]
    next_meeting = next((m for m in public if m["name"] in featured), public[0] if public else None)
    render("index.html", "index.html", root="", ld=discover.site_ld(site), alerts=data["alerts"], next_meeting=next_meeting,
           decisions=home_decisions(past, data["now"]),
           events=home_events(event_days),
           home={sec["id"]: home_items(sec, data["now"]) for sec in sections})
    for m in meetings:
        render("meeting.html", f"meetings/{m['id']}/index.html", root="../../", m=m, index=bool(m["entries"] or m["decisions"]) or not (m["past"] or m["closed"]),
               ld=discover.meeting_ld(site, m, discover.page_url(base, f"meetings/{m['id']}/index.html")))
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
        render("thanks.html", "contact/thanks/index.html", root="../../", index=False)
    render("services.html", "services/index.html", root="../")
    render("say.html", "have-your-say/index.html", root="../", next_input=next_input)
    render("search.html", "search/index.html", root="../")
    decided = [m for m in past if m["decisions"]]
    render("decisions.html", "decisions/index.html", root="../", decided=decided)
    render("decisions.md", "decisions.md", root="", decided=decided)
    render("decisions.xml", "decisions.xml", root="", decided=decided[:10])
    render("404.html", "404.html", root="/", index=False)
    render("about.html", "about/index.html", root="../")

    feed_items = sorted((i for sec in sections for i in sec["entries"]),
                        key=lambda i: (i["dt"], i["id"]), reverse=True)[:FEED_LIMIT]
    render("feed.xml", "feed.xml", root="", feed_items=feed_items, by_id=data["by_id"])

    render("llms.txt", "llms.txt", root="", next_meeting=next_meeting, decided=decided[:6])
    for name, text in (("search.json", search.index(meetings, sections, event_days, services)),
                       ("sitemap.xml", discover.sitemap(listed)), ("robots.txt", discover.robots(base)),
                       ("council.ics", discover.calendar(site, public, data["now"]))):
        (DIST_DIR / name).write_text(text, encoding="utf-8", newline="")

    total = sum(len(sec["entries"]) for sec in sections)
    print(f"built dist/: {total} items, {len(meetings)} meetings, {len(data['alerts'])} alerts")
