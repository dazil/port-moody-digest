"""Fetch every enabled source in the registry and update data/."""

import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import config, meetings, store
from .adapters import escribe, events, rss, sd43
from .fetch import Blocked, Fetcher


def _warn(message: str) -> None:
    print(f"  ! {message}")
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::warning::{message}")


def fetch_all(only: str | None = None) -> int:
    site = config.load_site()
    sources = [s for s in config.load_sources() if s["enabled"]]
    if only:
        sources = [s for s in sources if s["id"] == only]
        if not sources:
            raise SystemExit(f"no enabled source with id {only!r}")

    tz = ZoneInfo(site["timezone"])
    now = datetime.now(timezone.utc)
    fetcher = Fetcher(site["bot"]["user_agent"], site["bot"].get("min_delay_seconds", 2))
    status = store.load_state("status")
    failures = 0
    highlight_text = {}
    last_fetch = store.load_state("last_fetch")

    for source in sources:
        sid = source["id"]
        try:
            if source["type"] == "escribe":
                fresh = escribe.fetch(fetcher, source, tz, now)
                known = store.load_meetings()
                added = len(set(fresh) - set(known))
                known.update(fresh)
                store.save_meetings(known)
                print(f"  {sid}: {len(fresh)} meetings ({added} new)")
                meetings.update_agendas(fetcher, source, now, _warn)
            elif source["type"] == "highlights":
                highlight_text = meetings.update_highlights(fetcher, source)
            elif source["type"] == "events":
                # Calendars change slowly and take several page loads; check a few times a day.
                last = last_fetch.get(sid)
                wait = timedelta(hours=source.get("every_hours", 6))
                if last and now - datetime.fromisoformat(last) < wait:
                    print(f"  {sid}: checked recently")
                else:
                    found = events.fetch(fetcher, source, tz, now)
                    store.save_events(sid, found)
                    last_fetch[sid] = now.isoformat(timespec="seconds")
                    print(f"  {sid}: {len(found)} upcoming events")
            elif source["type"] == "sd43":
                fresh = sd43.fetch(fetcher, source, tz, now)
                merged, added = store.merge_items(store.load_items(sid), fresh)
                store.save_items(sid, merged)
                print(f"  {sid}: {len(fresh)} matched ({added} new)")
            else:
                content = fetcher.get(source["url"])
                if content is None:
                    print(f"  {sid}: not modified")
                else:
                    fresh = rss.parse(content, source, site["keywords"] + source.get("keywords", []), tz, now)
                    if source["mode"] == "snapshot":
                        store.save_items(sid, fresh)
                        print(f"  {sid}: {len(fresh)} current")
                    else:
                        merged, added = store.merge_items(store.load_items(sid), fresh)
                        store.save_items(sid, merged)
                        print(f"  {sid}: {len(fresh)} matched ({added} new)")
            status.pop(sid, None)
        except Blocked as e:
            failures += 1
            _warn(f"{sid}: skipped, {e}")
            status[sid] = {"error": "blocked by robots.txt"}
        except Exception as e:  # one broken source must not stop the rest
            failures += 1
            _warn(f"{sid}: {type(e).__name__}: {e}")
            # Only the kind of failure is recorded, so the file changes when
            # a source breaks or recovers, not on every run.
            status[sid] = {"error": type(e).__name__}

    fetcher.close()
    store.save_state("status", status)
    store.save_state("last_fetch", last_fetch)
    if not only:
        meetings.summarize(site, highlight_text, now, _warn)
    print(f"fetched {len(sources) - failures}/{len(sources)} sources")
    # Fail the run only when most sources are down (likely our problem, not theirs).
    return 1 if sources and failures > len(sources) / 2 else 0
