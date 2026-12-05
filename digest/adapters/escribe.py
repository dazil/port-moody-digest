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
            "has_video": bool(m.get("HasVideo")),
        }
    return meetings


def fetch(fetcher, source: dict, tz: ZoneInfo, now: datetime,
          days_back: int = 45, days_ahead: int = 90) -> dict[str, dict]:
    base = source["url"].rstrip("/") + "/"
    local_now = now.astimezone(tz)
    payload = fetcher.post_json(base + ENDPOINT, {
        "calendarStartDate": (local_now - timedelta(days=days_back)).strftime("%Y-%m-%d"),
        "calendarEndDate": (local_now + timedelta(days=days_ahead)).strftime("%Y-%m-%d"),
    })
    return parse(payload, base, tz)
