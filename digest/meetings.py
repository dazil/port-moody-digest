"""Meeting records: agenda items, the City's decision highlights, and AI summaries.

One file per meeting in data/meetings/. The agenda items are the record; the
summaries are a layer on top and are regenerated only when their input changes.
"""

from datetime import datetime, timedelta

from . import ai, store
from .adapters import escribe, highlights

REFETCH_AFTER = timedelta(hours=6)
WINDOW_BEFORE = timedelta(days=30)   # refetch agendas for meetings up to 30 days ahead
WINDOW_AFTER = timedelta(days=10)    # ... and 10 days back (video offsets appear after)


def _due(meeting: dict, last: str | None, now: datetime) -> bool:
    if not meeting.get("has_agenda"):
        return False
    if last is None:
        return True
    start = datetime.fromisoformat(meeting["start"])
    in_window = start - WINDOW_BEFORE <= now <= start + WINDOW_AFTER
    return in_window and now - datetime.fromisoformat(last) > REFETCH_AFTER


def update_agendas(fetcher, source: dict, now: datetime, log) -> None:
    base = source["url"].rstrip("/") + "/"
    state = store.load_state("agenda_fetch")
    fetched = 0
    for meeting in store.load_meetings().values():
        if not _due(meeting, state.get(meeting["id"]), now):
            continue
        try:
            page = fetcher.get(meeting["url"], conditional=False)
        except Exception as e:
            log(f"agenda {meeting['id']}: {type(e).__name__}: {e}")
            continue
        parsed = escribe.parse_agenda(page.decode("utf-8", "replace"), base)
        if parsed["items"]:
            detail = store.load_detail(meeting["id"])
            detail["items"] = parsed["items"]
            detail["video_file"] = parsed["video_file"]
            store.save_detail(meeting["id"], detail)
        state[meeting["id"]] = now.isoformat(timespec="seconds")
        fetched += 1
    store.save_state("agenda_fetch", state)
    print(f"  agendas: {fetched} fetched")


def update_highlights(fetcher, source: dict) -> dict[str, dict[str, dict]]:
    """Record which items the City has published highlights for. Returns the full text
    (kept in memory only, for summarizing) keyed by meeting id."""
    page = fetcher.get(source["url"], conditional=False)
    found = highlights.parse(page.decode("utf-8", "replace"))
    known = store.load_meetings()
    matched = 0
    for meeting_id, entries in found.items():
        if meeting_id not in known:
            continue
        detail = store.load_detail(meeting_id)
        if not detail.get("items"):
            continue
        detail["highlights"] = {k: {"title": e["title"]} for k, e in entries.items()}
        detail["highlights_url"] = source["url"]
        store.save_detail(meeting_id, detail)
        matched += 1
    print(f"  {source['id']}: highlights for {matched} meetings")
    return found


def summarize(site: dict, highlight_text: dict[str, dict[str, dict]], now: datetime, log,
              summarizer=None) -> None:
    if not site.get("ai", {}).get("enabled"):
        return
    if summarizer is None:
        if not ai.credentials_available(site):
            print("  summaries: skipped (no model available: see ai.backend in config/site.yml)")
            return
        summarizer = ai.Summarizer(site)

    written = 0
    meetings = sorted(store.load_meetings().values(), key=lambda m: m["start"], reverse=True)
    for meeting in meetings:
        detail = store.load_detail(meeting["id"])
        items = detail.get("items")
        if not items:
            continue
        try:
            subject = [i for i in items if ai.is_substantive(i)]
            h = ai.input_hash("preview", [ai.item_source(i) for i in subject])
            if subject and detail.get("preview", {}).get("input_hash") != h:
                detail["preview"] = {**summarizer.preview(meeting, items), "input_hash": h,
                                     "generated_at": now.isoformat(timespec="seconds")}
                store.save_detail(meeting["id"], detail)
                written += 1

            entries = highlight_text.get(meeting["id"])
            if entries:
                h = ai.input_hash("decisions", entries)
                if detail.get("decisions", {}).get("input_hash") != h:
                    detail["decisions"] = {**summarizer.decisions(meeting, entries), "input_hash": h,
                                           "generated_at": now.isoformat(timespec="seconds")}
                    store.save_detail(meeting["id"], detail)
                    written += 1
        except ai.AIError as e:
            log(f"summaries stopped: {e}")
            break
        except Exception as e:
            log(f"summary for {meeting['id']}: {type(e).__name__}: {e}")
            break
    print(f"  summaries: {written} written")
