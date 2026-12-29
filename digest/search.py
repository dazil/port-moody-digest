"""The list of everything the search page can find, loaded by static/search.js."""

import json

# Police releases stay out: search should not make old allegations about people easier to dig up.
SKIP_SECTIONS = {"police"}


def _row(kind: str, title: str, url: str, day: str = "", text: str = "", by: str = "") -> dict:
    row = {"k": kind, "t": title, "u": url, "d": day, "x": text, "b": by}
    return {k: v for k, v in row.items() if v}


def index(meetings: list[dict], sections: list[dict], event_days: list[dict], services: dict) -> str:
    rows = []
    for group in services["groups"]:
        rows += [_row("City service", s["title"], s["url"], text=s["note"]) for s in group["links"]]
    for m in meetings:
        page, day = f"meetings/{m['id']}/index.html", m["local"].date().isoformat()
        decided = {d["key"]: d["text"] for d in m["decisions"]}
        for e in m["entries"]:
            if not e["substantive"] and e["key"] not in decided:
                continue
            text = decided.get(e["key"]) or (f"{e['ai']['headline']}. {e['ai']['summary']}" if e["ai"] else "")
            rows.append(_row("Council decision" if e["key"] in decided else "Council agenda", e["title"],
                             f"{page}#item-{e['key']}", day, text, m["name"]))
    for sec in sections:
        if sec["id"] not in SKIP_SECTIONS:
            rows += [_row(sec["title"], i["title"], i["url"], i["local"].date().isoformat(), by=i["source_name"])
                     for i in sec["entries"]]
    for day in event_days:
        rows += [_row("Event", e["title"], e["url"], day["day"].isoformat(), by=e["source_name"])
                 for e in day["events"] if not e["internal"]]
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
