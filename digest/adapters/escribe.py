"""eSCRIBE public meeting portals (Port Moody, Coquitlam, Port Coquitlam, ...).

Uses the same JSON call the portal's own calendar page makes. It is
undocumented, so every field is read defensively. Only meeting metadata and
links to the municipality's own documents are kept; nothing is re-hosted.
"""

import html
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin
from zoneinfo import ZoneInfo

ENDPOINT = "MeetingsCalendarView.aspx/GetCalendarMeetings"
_TAGS = re.compile(r"<[^>]+>")


def _local(raw: str | None, tz: ZoneInfo) -> str | None:
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y/%m/%d %H:%M:%S").replace(tzinfo=tz).isoformat()
    except ValueError:
        return None


def parse(payload: dict, base_url: str, tz: ZoneInfo) -> dict[str, dict]:
    meetings = {}
    for m in payload.get("d") or []:
        start = _local(m.get("StartDate"), tz)
        if not m.get("ID") or not start:
            continue
        docs = []
        for d in m.get("MeetingDocumentLink") or []:
            if not d.get("Url"):
                continue
            docs.append({
                "title": d.get("Title") or d.get("Type") or "Document",
                "type": d.get("Type") or "",
                "url": urljoin(base_url, d["Url"]),
            })
        description = html.unescape(_TAGS.sub(", ", m.get("Description") or "")).strip(", ")
        meetings[m["ID"]] = {
            "id": m["ID"],
            "name": m.get("MeetingName") or m.get("MeetingType") or "Meeting",
            "type": m.get("MeetingType") or "",
            "start": start,
            "end": _local(m.get("EndDate"), tz),
            "location": description or m.get("Location") or "",
            "url": urljoin(base_url, f"Meeting.aspx?Id={m['ID']}&Agenda=Agenda&lang=English")
                   if m.get("HasAgenda") else base_url,
            "documents": docs,
            "has_agenda": bool(m.get("HasAgenda")),
            "has_video": bool(m.get("HasVideo")),
        }
    return meetings


def fetch(fetcher, source: dict, tz: ZoneInfo, now: datetime) -> dict[str, dict]:
    days_back, days_ahead = source.get("days_back", 45), source.get("days_ahead", 90)
    base = source["url"].rstrip("/") + "/"
    local_now = now.astimezone(tz)
    payload = fetcher.post_json(base + ENDPOINT, {
        "calendarStartDate": (local_now - timedelta(days=days_back)).strftime("%Y-%m-%d"),
        "calendarEndDate": (local_now + timedelta(days=days_ahead)).strftime("%Y-%m-%d"),
    })
    return parse(payload, base, tz)


# ---------------------------------------------------------------------------
# Agenda pages
# ---------------------------------------------------------------------------

import json  # noqa: E402

from bs4 import BeautifulSoup  # noqa: E402

_ITEM_CLASS = re.compile(r"^AgendaItem(\d+)$")
_BOOKMARKS = re.compile(r"Bookmarks\s*:\s*(\[.*?\])", re.S)
_VIDEO_FILE = re.compile(r"[\w\-]+\.mp4")


def _text(node) -> str:
    """Readable text of a rich-text block, one paragraph per line."""
    if node is None:
        return ""
    for br in node.find_all("br"):
        br.replace_with("\n")
    for block in node.find_all(["p", "li", "div", "tr"]):
        block.append("\n")
    lines = [" ".join(line.split()) for line in node.get_text().replace("\xa0", " ").split("\n")]
    return "\n".join(line for line in lines if line)


def parse_agenda(page: str, base_url: str) -> dict:
    """Agenda page → ordered items with their text, motions, documents and video offsets."""
    soup = BeautifulSoup(page, "html.parser")

    video_start = {}
    match = _BOOKMARKS.search(page)
    if match:
        try:
            for b in json.loads(match.group(1)):
                video_start[str(b["AgendaItemId"])] = int(b["TimeStart"]) // 1000
        except (ValueError, KeyError, TypeError):
            video_start = {}
    video_file = _VIDEO_FILE.search(page)

    items = []
    for div in soup.find_all("div", class_="AgendaItem"):
        key = next((m.group(1) for c in div.get("class", []) if (m := _ITEM_CLASS.match(c))), None)
        title = div.find(class_="AgendaItemTitle")
        if key is None or title is None:
            continue
        counter = div.find(class_="AgendaItemCounter")
        attachments, seen = [], set()
        for a in div.select(".AgendaItemAttachment a.Link"):
            url = urljoin(base_url, a.get("href", ""))
            if url in seen or not a.get("href"):
                continue
            seen.add(url)
            attachments.append({"title": " ".join(a.get_text().split()), "url": url})
        items.append({
            "key": key,
            "number": counter.get_text(strip=True) if counter else "",
            "title": " ".join(title.get_text().split()),
            "description": _text(div.find(class_="AgendaItemDescription")),
            "recommendations": [t for m in div.select(".AgendaItemMotion .MotionText") if (t := _text(m))],
            "attachments": attachments,
            "video_start": video_start.get(key),
        })
    return {"items": items, "video_file": video_file.group(0) if video_file else None}
