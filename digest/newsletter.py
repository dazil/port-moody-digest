"""Weekly email issue, handed to Buttondown (https://docs.buttondown.com/api-emails-create).

Buttondown holds the subscriber list; this module only writes the issue. An
email cannot be corrected once sent, so it is stricter than the site: only
sources whose permission is settled are included, and police items never are.
"""

import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

from . import build, store

API_URL = "https://api.buttondown.com/v1/emails"
API_VERSION = "2026-11-10"
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
CATCH_UP = timedelta(hours=48)      # how late an issue may go out if the host was off
CLEARED = {"granted", "not-required"}
SECTIONS = ("news", "city", "community", "government")
PER_SECTION = 10


def due_issue(settings: dict, local_now: datetime) -> str | None:
    """The date of the issue that should go out now, or None outside its window."""
    back = (local_now.weekday() - WEEKDAYS.index(settings["weekday"])) % 7
    slot = (local_now - timedelta(days=back)).replace(hour=settings["hour"], minute=0, second=0, microsecond=0)
    if slot <= local_now < slot + CATCH_UP:
        return slot.date().isoformat()
    return None


def missing_settings(site: dict) -> list[str]:
    """Settings without which an email would be unlawful or have broken links."""
    needed = {"base_url": site.get("base_url"), "owner.name": site["owner"].get("name"),
              "owner.contact_url": build.contact_link(site, "/"),
              "newsletter.username": site["newsletter"].get("username"),
              "newsletter.mailing_address": site["newsletter"].get("mailing_address")}
    return [name for name, value in needed.items() if not value]


def _safe_text(text: str) -> str:
    """Stop braces in source text from being read as Buttondown template code."""
    return text.replace("{", "(").replace("}", ")")


def compose(data: dict, already_decided: list[str]) -> dict | None:
    """Build the issue from build.gather() output. None if there is nothing to say."""
    now, tz = data["now"], data["tz"]
    week_ago = now - timedelta(days=7)
    last_day = now.astimezone(tz).date() + timedelta(days=7)

    meetings = [m for m in data["upcoming"] if m["dt"] < now + timedelta(days=8) and not m["closed"]]
    decided = [m for m in data["past"] if m["decisions"] and m["id"] not in already_decided
               and m["dt"] > now - timedelta(days=28)]
    sections = []
    for sec in data["sections"]:
        if sec["id"] not in SECTIONS:
            continue
        entries = [i for i in sec["entries"] if week_ago < i["dt"] <= now
                   and data["by_id"][i["source"]]["permission"] in CLEARED]
        if entries:
            sections.append({**sec, "entries": entries[:PER_SECTION], "more": len(entries) - PER_SECTION
                             if len(entries) > PER_SECTION else 0})
    event_days = []
    for day in data["event_days"]:
        events = [e for e in day["events"] if not e["internal"]]
        if day["day"] < last_day and events:
            event_days.append({"day": day["day"], "events": events})

    if not (meetings or decided or sections or event_days):
        return None
    env = build.template_env()
    env.filters["safe_text"] = _safe_text
    site = data["site"]
    local = now.astimezone(tz)
    body = env.get_template("newsletter.html").render(
        site=site, base=site["base_url"].rstrip("/"),
        contact=build.contact_link(site, site["base_url"].rstrip("/") + "/"), meetings=meetings, decided=decided,
        sections=sections, event_days=event_days)
    return {"subject": f"{site['name']}: {local:%B} {local.day}, {local.year}", "body": body,
            "decided_ids": [m["id"] for m in decided]}


def deliver(issue: dict, issue_date: str, mode: str, username: str, api_key: str,
            client: httpx.Client) -> None:
    # Buttondown sends immediately unless a status is given, so it is always explicit.
    status = {"draft": "draft", "send": "about_to_send"}[mode]
    headers = {"Authorization": f"Token {api_key}", "X-API-Version": API_VERSION,
               # Same key on a retry returns the first result instead of a second email.
               "X-Idempotency-Key": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{API_URL}/{username}/{issue_date}/{mode}"))}
    if mode == "send":
        # Buttondown requires this once per key to confirm that sending is intended.
        headers["X-Buttondown-Live-Dangerously"] = "true"
    response = client.post(API_URL, headers=headers, json={
        "subject": issue["subject"], "body": issue["body"], "status": status, "slug": f"issue-{issue_date}"})
    if response.status_code != 201:
        raise RuntimeError(f"Buttondown answered {response.status_code}: {response.text[:300]}")


def run(now: datetime | None = None, client: httpx.Client | None = None) -> int:
    data = build.gather(now)
    site = data["site"]
    settings = site.get("newsletter") or {}
    mode = settings.get("mode", "off")
    if mode in ("off", False):      # YAML reads a bare off as False
        return 0
    if mode not in ("draft", "send"):
        print(f"  ! newsletter: unknown mode {mode!r}")
        return 1
    issue_date = due_issue(settings, data["now"].astimezone(data["tz"]))
    state = store.load_state("newsletter")
    if not issue_date or state.get("last_issue") == issue_date:
        return 0

    missing = missing_settings(site)
    api_key = os.environ.get("BUTTONDOWN_API_KEY")
    if not api_key:
        missing.append("BUTTONDOWN_API_KEY")
    if missing:
        print(f"  ! newsletter: not sent, missing {', '.join(missing)}")
        return 1

    issue = compose(data, state.get("decided", []))
    if issue:
        try:
            deliver(issue, issue_date, mode, settings["username"], api_key, client or httpx.Client(timeout=30))
        except (httpx.HTTPError, RuntimeError) as e:
            print(f"  ! newsletter: {type(e).__name__}: {e}")
            return 1
    decided = state.get("decided", []) + (issue["decided_ids"] if issue else [])
    store.save_state("newsletter", {"last_issue": issue_date, "decided": decided[-50:]})
    print(f"  newsletter {issue_date}: {'nothing to report' if not issue else 'draft created' if mode == 'draft' else 'sent'}")
    return 0


def preview(path: str) -> int:
    issue = compose(build.gather(datetime.now(timezone.utc)), store.load_state("newsletter").get("decided", []))
    if not issue:
        print("nothing to report this week")
        return 0
    Path(path).write_text(f"<!doctype html><meta charset=utf-8><title>{issue['subject']}</title>\n{issue['body']}",
                          encoding="utf-8")
    print(f"{issue['subject']} -> {path}")
    return 0
