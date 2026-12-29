import json
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import httpx
import pytest

from digest import build, newsletter, store

TZ = ZoneInfo("America/Vancouver")
SATURDAY = datetime(2026, 12, 5, 17, 17, tzinfo=timezone.utc)      # 9:17 am local
SETTINGS = {"username": "u", "mode": "draft", "weekday": "saturday", "hour": 8, "mailing_address": "Box 1"}


def item(source, title, **over):
    return {"source": source, "title": title, "url": "https://example.ca/x", "author": None,
            "source_name": source, "dt": SATURDAY, "local": SATURDAY.astimezone(TZ), **over}


def make_data(**settings):
    site = {"name": "Digest", "tagline": "T", "municipality": "Town", "base_url": "https://d.example",
            "owner": {"name": "Owner", "contact_url": "https://d.example/c"},
            "newsletter": {**SETTINGS, **settings}}
    return {"site": site, "tz": TZ, "now": SATURDAY, "upcoming": [], "past": [], "event_days": [],
            "by_id": {"ok": {"permission": "not-required"}, "unread": {"permission": "unreviewed"}},
            "sections": [{"id": "news", "title": "News", "entries": [item("ok", "Cleared {{ x }}"), item("unread", "Uncleared")]},
                         {"id": "police", "title": "Police", "entries": [item("ok", "Arrest")]}]}


@pytest.fixture
def sandbox(monkeypatch, tmp_path):
    """Run against made-up data, a temporary state folder and a fake Buttondown."""
    calls, reply = [], {"status": 201}

    def handler(request):
        calls.append(request)
        return httpx.Response(reply["status"], json={})

    def go(data):
        monkeypatch.setattr(build, "gather", lambda now=None: data)
        return newsletter.run(client=httpx.Client(transport=httpx.MockTransport(handler)))

    monkeypatch.setattr(store, "DATA_DIR", tmp_path)
    monkeypatch.setenv("BUTTONDOWN_API_KEY", "k")
    return go, calls, reply


@pytest.mark.parametrize("local, expected", [
    ((2026, 12, 5, 7, 59), None), ((2026, 12, 5, 8, 17), "2026-12-05"),
    ((2026, 12, 6, 23, 0), "2026-12-05"), ((2026, 12, 7, 8, 0), None), ((2026, 12, 9, 12, 0), None)])
def test_issue_is_due_only_in_its_window(local, expected):
    assert newsletter.due_issue(SETTINGS, datetime(*local, tzinfo=TZ)) == expected


def test_issue_leaves_out_uncleared_sources_and_police_and_defuses_template_code():
    body = newsletter.compose(make_data(), [])["body"]
    assert "Cleared (( x ))" in body
    assert "Uncleared" not in body and "Arrest" not in body
    assert "{{ unsubscribe_url }}" in body and "Box 1" in body


def test_draft_is_explicit_and_created_once(sandbox):
    go, calls, _ = sandbox
    assert go(make_data()) == 0 and go(make_data()) == 0
    assert len(calls) == 1
    assert json.loads(calls[0].content)["status"] == "draft"
    assert "X-Buttondown-Live-Dangerously" not in calls[0].headers


def test_failed_delivery_is_retried_with_the_same_idempotency_key(sandbox):
    go, calls, reply = sandbox
    reply["status"] = 500
    assert go(make_data(mode="send")) == 1
    reply["status"] = 201
    next_day = {**make_data(mode="send"), "now": SATURDAY + timedelta(days=1)}
    assert go(next_day) == 0
    assert len({c.headers["X-Idempotency-Key"] for c in calls}) == 1 and len(calls) == 2
    assert json.loads(calls[1].content)["status"] == "about_to_send"


@pytest.mark.parametrize("change", [{"mode": "off"}, {"mode": False}, {"mailing_address": ""}, {"mode": "typo"}])
def test_nothing_is_sent_when_off_or_incomplete(sandbox, change):
    go, calls, _ = sandbox
    go(make_data(**change))
    assert calls == []
