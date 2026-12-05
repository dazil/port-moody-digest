from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from digest import config, store
from digest.adapters import escribe, rss

TZ = ZoneInfo("America/Vancouver")
NOW = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
KEYWORDS = ["Port Moody", "PoMo"]


def feed(items: str) -> bytes:
    return f'<?xml version="1.0"?><rss version="2.0"><channel>{items}</channel></rss>'.encode()


def source(**over):
    return {"id": "s", "filter": "all", **over}


def test_city_feed_nonstandard_date_is_read_as_local_time():
    xml = feed("<item><title>Snow</title><link>https://example.ca/a</link>"
               "<pubDate>Fri, 04 December 2026 12:00:00</pubDate></item>")
    [item] = rss.parse(xml, source(), KEYWORDS, TZ, NOW)
    expected = datetime(2026, 12, 4, 12, 0, tzinfo=TZ).astimezone(timezone.utc)
    assert datetime.fromisoformat(item["published"]) == expected
    assert item["date_from_source"] is True


def test_keyword_filter_reads_description_but_does_not_store_it():
    xml = feed(
        "<item><title>Arrest made</title><link>https://example.ca/1</link>"
        "<description>Police in Port Moody say...</description></item>"
        "<item><title>Surrey budget</title><link>https://example.ca/2</link>"
        "<description>Nothing local</description></item>"
        "<item><title>Pomodoro recipes</title><link>https://example.ca/3</link></item>")
    items = rss.parse(xml, source(filter="keywords"), KEYWORDS, TZ, NOW)
    assert [i["title"] for i in items] == ["Arrest made"]
    assert set(items[0]) == {"id", "source", "title", "url", "author", "published",
                             "date_from_source", "first_seen"}


def test_byline_is_captured_and_excluded_titles_dropped():
    xml = feed(
        "<item><title>Story</title><link>https://example.ca/1</link>"
        "<author>Jane Reporter</author></item>"
        "<item><title>No alerts in effect, Pleasantside</title><link>https://example.ca/2</link></item>")
    items = rss.parse(xml, source(exclude_titles=["No alerts in effect"]), KEYWORDS, TZ, NOW)
    assert len(items) == 1 and items[0]["author"] == "Jane Reporter"


def test_items_without_a_usable_link_are_skipped():
    xml = feed("<item><title>Bad</title><link>javascript:alert(1)</link></item>")
    assert rss.parse(xml, source(), KEYWORDS, TZ, NOW) == []


def test_merge_keeps_first_seen_and_records_headline_changes():
    old = [{"id": "a", "title": "Old headline", "first_seen": "t0", "published": "p", "author": None}]
    fresh = [{"id": "a", "title": "New headline", "first_seen": "t1", "published": "p", "author": "X"},
             {"id": "b", "title": "Other", "first_seen": "t1", "published": "p", "author": None}]
    merged, added = store.merge_items(old, fresh)
    a = next(i for i in merged if i["id"] == "a")
    assert added == 1
    assert a["first_seen"] == "t0" and a["title"] == "New headline"
    assert a["previous_titles"] == ["Old headline"] and a["author"] == "X"


def test_escribe_meeting_is_parsed_with_absolute_links():
    payload = {"d": [{
        "ID": "abc", "MeetingName": "Regular Council", "MeetingType": "Regular Council",
        "StartDate": "2026/12/08 19:00:00", "EndDate": "2026/12/08 21:00:00",
        "Description": "Council Chambers<br/>100 Newport Drive", "HasAgenda": True, "HasVideo": False,
        "MeetingDocumentLink": [
            {"Title": "Agenda (PDF)", "Type": "Agenda", "Url": "/FileStream.ashx?DocumentId=1"},
            {"Title": "Video", "Type": "Video", "Url": "./Players/ISIStandAlonePlayer.aspx?Id=abc"},
            {"Title": "Broken", "Type": "Agenda", "Url": None}]},
        {"ID": None, "StartDate": "2026/12/08 19:00:00"},
        {"ID": "bad-date", "StartDate": "soon"}]}
    meetings = escribe.parse(payload, "https://pub-x.escribemeetings.com/", TZ)
    assert list(meetings) == ["abc"]
    m = meetings["abc"]
    assert datetime.fromisoformat(m["start"]) == datetime(2026, 12, 8, 19, 0, tzinfo=TZ)
    assert m["location"] == "Council Chambers, 100 Newport Drive"
    assert [d["url"] for d in m["documents"]] == [
        "https://pub-x.escribemeetings.com/FileStream.ashx?DocumentId=1",
        "https://pub-x.escribemeetings.com/Players/ISIStandAlonePlayer.aspx?Id=abc"]


def test_registry_is_valid_and_unpermitted_sources_are_off():
    sources = {s["id"]: s for s in config.load_sources()}
    # Sources whose terms forbid aggregation stay off until permission is granted.
    assert sources["tricities-dispatch"]["enabled"] is False
    assert sources["daily-hive"]["enabled"] is False
    sections = {sec["id"] for sec in config.load_site()["sections"]} | {"alerts", "meetings"}
    assert all(s["section"] in sections for s in sources.values())
