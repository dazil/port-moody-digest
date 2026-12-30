import json
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from digest import build, config, store
from digest.adapters import escribe, events, rss, sd43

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
    assert sources["daily-hive"]["enabled"] is False
    assert sources["anmore"]["enabled"] is False
    sections = {sec["id"] for sec in config.load_site()["sections"]} | {"alerts", "meetings", "events"}
    assert all(s["section"] in sections for s in sources.values())


# ---- meetings, summaries and their checks -----------------------------------

from digest import ai, verify  # noqa: E402
from digest.adapters import highlights  # noqa: E402

AGENDA = """
<div class='AgendaItemContainer'><div class='AgendaItem AgendaItem7'>
 <div class='AgendaItemCounter'>4.2</div><div class='AgendaItemTitle'><a>Fees Bylaw</a></div>
 <div class='AgendaItemDescription RichText'><p>Report: Finance Division</p></div>
 <div class='AgendaItemAttachment'><a class='Link' href="filestream.ashx?DocumentId=1">Report.pdf</a></div>
 <div class='AgendaItemAttachment'><a class='Link' href="filestream.ashx?DocumentId=1">Report.pdf</a></div>
 <ul class='AgendaItemMotions'><li class='AgendaItemMotion'><div class='MotionText RichText'>
   <p>THAT Bylaw No. 3562 be adopted.</p></div></li></ul>
</div></div>
<div class='AgendaItem AgendaItem9'><div class='AgendaItemCounter'>5.</div>
 <div class='AgendaItemTitle'><a>New Business</a></div></div>
<script>var x = { Bookmarks : [{"AgendaItemId":7,"TimeStart":90500,"TimeEnd":99000}] }; f("2026-11-24.mp4")</script>
"""


def test_agenda_items_are_parsed_with_motions_documents_and_video_offsets():
    parsed = escribe.parse_agenda(AGENDA, "https://pub-x.escribemeetings.com/")
    first, second = parsed["items"]
    assert (first["key"], first["number"], first["title"]) == ("7", "4.2", "Fees Bylaw")
    assert first["recommendations"] == ["THAT Bylaw No. 3562 be adopted."]
    assert first["attachments"] == [{"title": "Report.pdf",
                                     "url": "https://pub-x.escribemeetings.com/filestream.ashx?DocumentId=1"}]
    assert first["video_start"] == 90 and parsed["video_file"] == "2026-11-24.mp4"
    assert ai.is_substantive(first) and not ai.is_substantive(second)


def test_highlights_are_matched_to_meeting_and_item():
    page = """<ul><li><a href="https://pub-x.escribemeetings.com/Meeting.aspx?Id=ABC-1&amp;Agenda=Agenda&amp;Item=7&amp;Tab=attachments">
      Fees Bylaw</a> – Council adopted the 2027 Fees Bylaw.</li><li><a href="/other">Unrelated</a> text</li></ul>"""
    assert highlights.parse(page) == {"abc-1": {"7": {
        "title": "Fees Bylaw", "text": "Fees Bylaw – Council adopted the 2027 Fees Bylaw."}}}


SOURCE = ("2027 Fees Bylaw, No. 3562\nReport: Finance Division\n"
          "Recommendation: THAT the 2027 Fees Bylaw be given first three readings; fees rise 3.5%.")


def test_grounded_summary_passes():
    assert verify.check(["Council to consider 2027 fees",
                         "Staff ask Council to give the Fees Bylaw its first three readings. Fees rise 3.5%."],
                        ["THAT the 2027 Fees Bylaw be given first three readings"], SOURCE) == []


def test_ungrounded_summaries_are_rejected():
    def reasons(text, quotes=("THAT the 2027 Fees Bylaw be given first three readings",)):
        return " | ".join(verify.check([text], list(quotes), SOURCE))

    assert "quote not found" in reasons("Fees are on the agenda.", ["THAT the bylaw be adopted tonight at once"])
    assert "no supporting quote" in reasons("Fees are on the agenda.", [])
    assert "number not in source: 12" in reasons("Fees will rise 12%.")
    assert "name not in source: smith" in reasons("A report from Councillor Smith covers fees.")
    assert "outcome word not in source: approv" in reasons("Council approved the fees.")
    assert "too short" in reasons("Fees are on the agenda.", ["Fees Bylaw"])


class FakeClient:
    """Stands in for the Anthropic client; returns a canned JSON reply."""

    def __init__(self, reply):
        self.reply, self.requests = reply, []
        self.beta = self
        self.messages = self

    def stream(self, **kwargs):
        self.requests.append(kwargs)
        client = self

        class Stream:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def get_final_message(self):
                import json
                from types import SimpleNamespace as NS
                return NS(stop_reason="end_turn", model=kwargs["model"],
                          content=[NS(type="text", text=json.dumps(client.reply))])
        return Stream()


SITE = {"name": "Digest", "municipality": "Port Moody", "region": "British Columbia", "ai": {}}
MEETING = {"name": "Regular Council", "start": "2026-12-08T19:00:00-07:00"}
ITEMS = [{"key": "7", "title": "2027 Fees Bylaw, No. 3562", "description": "Report: Finance Division",
          "recommendations": ["THAT the 2027 Fees Bylaw be given first three readings; fees rise 3.5%."],
          "attachments": []},
         {"key": "9", "title": "New Business", "description": "", "recommendations": [], "attachments": []}]


def test_preview_keeps_verified_items_and_flags_the_rest():
    client = FakeClient({"overview": "Fees are the main item.", "items": [
        {"key": "7", "headline": "Council to consider 2027 fees", "importance": "high",
         "summary": "Staff ask Council to give the Fees Bylaw its first three readings.",
         "evidence": ["THAT the 2027 Fees Bylaw be given first three readings"]},
        {"key": "404", "headline": "Invented", "summary": "Not on the agenda.", "importance": "low",
         "evidence": ["nothing"]}]})
    result = ai.Summarizer(SITE, client=client).preview(MEETING, ITEMS)
    assert list(result["items"]) == ["7"] and result["items"]["7"]["ok"] and result["overview_ok"]
    sent = client.requests[0]["messages"][0]["content"]
    assert '<item key="7">' in sent and "New Business" not in sent    # headings are not sent

    client.reply["items"][0]["summary"] = "Council approved a 9% increase proposed by Mayor Smith."
    bad = ai.Summarizer(SITE, client=client).preview(MEETING, ITEMS)["items"]["7"]
    assert not bad["ok"] and len(bad["rejected_for"]) >= 3


def test_decisions_are_checked_against_the_citys_own_words():
    entries = {"7": {"title": "Fees Bylaw", "text": "Fees Bylaw – Council adopted the 2027 Fees Bylaw."}}
    client = FakeClient({"items": [{"key": "7", "decision": "Council adopted the 2027 Fees Bylaw.",
                                    "evidence": ["Council adopted the 2027 Fees Bylaw."]}]})
    assert ai.Summarizer(SITE, client=client).decisions(MEETING, entries)["items"]["7"]["ok"]
    client.reply["items"][0]["decision"] = "Council defeated the 2027 Fees Bylaw."
    assert not ai.Summarizer(SITE, client=client).decisions(MEETING, entries)["items"]["7"]["ok"]


def test_library_and_pomoarts_events_are_parsed():
    from datetime import date
    from digest.adapters import events
    lib = """<div class="col-span-2"><h1 class="title">Babytime</h1><span class="rounded-lg">Babies</span>
      <p><span>07</span><br><span>Dec</span></p><h2><span>Monday</span><span>11:00 am - 11:30 am</span></h2>
      <span class="pmpl-event-label-box">Drop-in</span></div>
      <div class="col-span-2"><h1 class="title">New Year Craft</h1><p><span>03</span><span>Jan</span></p>
      <h2><span>1:00 pm - 2:30 pm</span></h2></div>"""
    a, b = events.parse_pmpl(lib, {"id": "lib", "url": "https://lib/events"}, TZ, date(2026, 12, 5))
    assert a["title"] == "Babytime" and a["tags"] == ["Babies", "Drop-in"]
    assert datetime.fromisoformat(a["start"]) == datetime(2026, 12, 7, 11, 0, tzinfo=TZ)
    assert datetime.fromisoformat(a["end"]) == datetime(2026, 12, 7, 11, 30, tzinfo=TZ)
    assert datetime.fromisoformat(b["start"]) == datetime(2027, 1, 3, 13, 0, tzinfo=TZ)   # year rolls over

    arts = """<div class="category-collection-item"><a href="/e/sip"><h3>Sip N Shop</h3></a>
      <div class="single-day-event-date">Fri , 4 Dec 2026</div>
      <div class="multi-day-event-date w-condition-invisible">1 Jan 2020 - 2 Jan 2020</div></div>"""
    [e] = events.parse_pomoarts(arts, {"id": "arts", "url": "https://arts/events"}, TZ, date(2026, 12, 5))
    assert (e["title"], e["start"], e["end"], e["all_day"]) == ("Sip N Shop", "2026-12-04", None, True)
    assert e["url"] == "https://arts/e/sip"


def sd43_source():
    return source(id="sd43", homepage="https://www.sd43.bc.ca/")


def test_sd43_items_keep_only_headline_date_and_link():
    payload = {"IsSuccess": True, "Result": {"Items": [
        {"Title": " Transition  Night ", "Url": "/{s}/transition-night.1", "PromStartUtc": "2612041600",
         "Description": "Body text"},
        {"Title": "", "Url": "/x"}]}}
    [item] = sd43.parse(payload, sd43_source(), NOW)
    assert item["title"] == "Transition Night"
    assert item["url"] == "https://www.sd43.bc.ca/transition-night.1"
    assert item["published"] == "2026-12-04T16:00:00+00:00" and item["date_from_source"]
    assert "Body text" not in str(item)


def test_sd43_empty_answer_is_an_error_not_silence():
    with pytest.raises(ValueError):
        sd43.parse({"IsSuccess": True, "Result": {"Items": []}}, sd43_source(), NOW)


def test_home_decisions_skip_ceremony_and_lead_with_importance():
    def entry(key, importance, recs=True):
        return {"key": key, "ai": {"importance": importance} if importance else None, "recommendations": ["r"] if recs else []}
    meeting = {"dt": NOW, "entries": [entry("choir", None, recs=False), entry("minor", "low"), entry("mid", "medium"), entry("big", "high")],
               "decisions": [{"key": k, "text": f"{k} decided."} for k in ("choir", "minor", "mid", "big")]}
    assert [d["key"] for d in build.home_decisions([meeting], NOW)] == ["big", "mid"]


def test_short_keeps_whole_sentences_and_abbreviations():
    text = "Council closed part of St. Johns Street under Bylaw No. 12. " + "A" * 200 + "."
    assert build._short(text) == "Council closed part of St. Johns Street under Bylaw No. 12."


def test_home_items_drop_old_posts_and_limit_each_source():
    def post(title, src="a", days=1):
        return {"title": title, "source": src, "dt": NOW - timedelta(days=days)}
    entries = [post("1"), post("2"), post("3"), post("4", "b"), post("old", "c", 90)]
    assert [i["title"] for i in build.home_items({"id": "community", "entries": entries}, NOW)] == ["1", "2", "4"]
    news = [post("What’s On: Dec. 22"), post("Story")]
    assert [i["title"] for i in build.home_items({"id": "news", "entries": news}, NOW)] == ["Story"]


def tribe_event(title, **over):
    return {"title": title, "url": "https://example.ca/e", "start_date": "2026-12-31 19:30:00", "end_date": "2026-12-31 22:30:00",
            "utc_start_date": "2027-01-01 02:30:00", "all_day": False, "categories": [], "venue": [], **over}


def test_tribe_events_use_local_time_and_filters():
    page = json.dumps({"events": [
        tribe_event("Rock &amp; Roll"), tribe_event("Class", categories=[{"name": "Adult Art Program"}]),
        tribe_event("Duplicate", venue={"venue": "Evergreen Arts"}), tribe_event("Bad link", url="javascript:x")]})
    src = source(exclude_categories=["Adult Art Program"], exclude_venues=["Evergreen Arts"])
    [e] = events.parse_tribe(page, src, TZ, NOW.date())
    assert e["title"] == "Rock & Roll" and e["start"].startswith("2026-12-31T19:30:00")


def test_ldjson_events_skip_broken_blocks():
    block = '<script type="application/ld+json">%s</script>'
    all_day = {"@type": "Event", "name": "Bird count", "url": "https://example.ca/c", "startDate": "2027-01-02T00:00:00"}
    page = block % "{oops" + block % json.dumps(all_day) + block % json.dumps({"@type": "Event", "name": "Bird walk", "url": "https://example.ca/b",
                                                 "startDate": "2026-12-08T12:30:00-07:00"})
    count, walk = events.parse_ldjson(page, source(), TZ, NOW.date())
    assert (count["title"], count["all_day"], count["start"]) == ("Bird count", True, "2027-01-02")
    assert (walk["title"], walk["all_day"]) == ("Bird walk", False)


def test_home_events_limit_neighbouring_towns():
    def e(title, nearby):
        return {"title": title, "nearby": nearby}
    days = [{"day": 1, "events": [e("n1", True), e("n2", True), e("n3", True), e("local", False)]}]
    assert [x["title"] for x in build.home_events(days)] == ["n1", "n2", "local"]


def test_card_events_infer_year_times_and_ranges():
    def card(title, when, href="/e"):
        return f'<div class="c"><a href="{href}"><p class="t">{title}</p><p class="d">{when}</p></a></div>'
    page = (card("Concert", "January 16 @ 7:30 pm") + card("Show", "December 20 - January 9") + card("Winter Closure", "January 2")
            + card("Museum", "January 4, 2027 10:30 am - 11:30 am") + card("No date", "Date to come"))
    src = source(url="https://example.ca/events", select={"card": ".c", "title": ".t", "date": ".d"}, exclude_titles=["closure"])
    concert, show, museum = events.parse_cards(page, src, TZ, NOW.date())
    assert concert["start"].startswith("2027-01-16T19:30") and concert["url"] == "https://example.ca/e"
    assert (show["start"], show["end"], show["all_day"]) == ("2026-12-20", "2027-01-09", True)
    assert museum["end"].startswith("2027-01-04T11:30")


def test_market_season_becomes_weekly_events_from_today():
    page = "<a>Port Moody Farmers Market</a> <a>Community</a> <p>Port Moody Winter Market runs every Sunday from November 1, 2026 to January 10, 2027 at our NEW location.</p><p>Coquitlam Farmers Market runs every Sunday at the Lot from May 3rd, 2026 to October 25th, 2026.</p>"
    src = source(url="https://m.example/", homepage="https://m.example/market", match="Port Moody", hours={"Sunday": ["10:00", "14:00"]})
    got = events.parse_market(page, src, TZ, date(2026, 12, 30))
    assert [e["start"][:16] for e in got] == ["2027-01-03T10:00", "2027-01-10T10:00"]
    assert got[0]["title"] == "Port Moody Winter Market"


def test_civicplus_feed_reads_event_dates_not_publish_dates():
    page = """<?xml version="1.0"?><rss xmlns:calendarEvent="https://c.example"><channel>
      <item><title>Repair Cafe</title><link>https://c.example/1</link><pubDate>Thu, 10 Dec 2026 11:34:09 -0700</pubDate>
        <calendarEvent:EventDates> January 9, 2027 </calendarEvent:EventDates><calendarEvent:EventTimes>10:00 AM - 02:00 PM</calendarEvent:EventTimes></item>
      <item><title>Council Meeting</title><link>https://c.example/2</link><calendarEvent:EventDates>January 11, 2027</calendarEvent:EventDates></item>
      </channel></rss>"""
    got, = events.parse_civicplus(page, source(exclude_titles=["council"]), TZ, date(2026, 12, 30))
    assert got["start"].startswith("2027-01-09T10:00") and got["end"].startswith("2027-01-09T14:00")


def test_libnet_keeps_one_off_events_only():
    def row(title, day, **extra):
        return {"title": title, "url": "https://l.example/" + day, "event_start": f"2027-01-{day} 10:00:00", "event_end": f"2027-01-{day} 11:00:00",
                "library": "Branch - Main", "ages": "Kids, Teens", "private_event": "0", "changed": None, **extra}
    page = json.dumps([row("Storytime", "05"), row("Storytime", "12"), row("Lunar New Year", "30"), row("Online Talk", "20", library="Branch - Virtual")])
    got, = events.parse_libnet(page, source(), TZ, date(2026, 12, 30))
    assert got["title"] == "Lunar New Year" and got["tags"] == ["Kids", "Teens"]
