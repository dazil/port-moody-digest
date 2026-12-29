"""Files that help search engines, AI assistants and calendar apps read the site."""

from datetime import datetime, timedelta, timezone


def page_url(base: str, out: str) -> str:
    """The public address of a built file: folders rather than their index.html."""
    return f"{base}/{out.removesuffix('index.html')}"


def sitemap(urls: list[str]) -> str:
    rows = "".join(f"<url><loc>{u}</loc></url>\n" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{rows}</urlset>\n")


def robots(base: str) -> str:
    """Open to search engines and AI assistants. Training is declined because most headlines are other publishers'."""
    return ("User-agent: *\n"
            "Content-Signal: search=yes, ai-input=yes, ai-train=no\n"
            "Allow: /\n\n"
            f"Sitemap: {base}/sitemap.xml\n")


def _ics_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    """Calendar lines may hold at most 75 bytes; longer ones continue after a line break and a space."""
    out, size = "", 0
    for ch in line:
        width = len(ch.encode("utf-8"))
        if size + width > 73:
            out, size = out + "\r\n ", 1
        out, size = out + ch, size + width
    return out


def calendar(site: dict, meetings: list[dict], now: datetime) -> str:
    """Public council meetings as a calendar that phones and desktop apps can subscribe to."""
    stamp = lambda d: d.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    host = site["base_url"].split("//")[-1]
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{site['name']}//EN", "CALSCALE:GREGORIAN",
             f"X-WR-CALNAME:{_ics_text(site['municipality'])} council meetings", "REFRESH-INTERVAL;VALUE=DURATION:PT12H"]
    for m in meetings:
        end = datetime.fromisoformat(m["end"]) if m.get("end") else m["dt"] + timedelta(hours=2)
        lines += ["BEGIN:VEVENT", f"UID:{m['id']}@{host}", f"DTSTAMP:{stamp(now)}", f"DTSTART:{stamp(m['dt'])}",
                  f"DTEND:{stamp(end)}", f"SUMMARY:{_ics_text(m['name'])}",
                  f"LOCATION:{_ics_text(m.get('location') or '')}",
                  f"URL:{page_url(site['base_url'], 'meetings/' + m['id'] + '/index.html')}", "END:VEVENT"]
    return "\r\n".join(_fold(x) for x in lines + ["END:VCALENDAR"]) + "\r\n"


def meeting_ld(site: dict, m: dict, url: str) -> dict:
    """schema.org description of a meeting."""
    virtual = "zoom" in (m.get("location") or "").lower() or "electronic" in (m.get("location") or "").lower()
    data = {"@context": "https://schema.org", "@type": "Event", "name": f"{site['municipality']} {m['name']} meeting",
            "startDate": m["start"], "url": url, "eventStatus": "https://schema.org/EventScheduled",
            "organizer": {"@type": "GovernmentOrganization", "name": f"City of {site['municipality']}"},
            "sameAs": m["url"]}
    if m.get("end"):
        data["endDate"] = m["end"]
    if m.get("location"):
        data["location"] = ({"@type": "VirtualLocation", "name": m["location"], "url": m["url"]} if virtual else
                            {"@type": "Place", "name": m["location"].split(",")[0], "address": m["location"]})
    return data


def site_ld(site: dict) -> dict:
    return {"@context": "https://schema.org", "@type": "WebSite", "name": site["name"], "url": site["base_url"] + "/",
            "description": site["tagline"], "inLanguage": site["language"],
            "about": {"@type": "City", "name": f"{site['municipality']}, {site['region']}"},
            "publisher": {"@type": "Organization", "name": site["name"], "url": site["base_url"] + "/",
                          "logo": site["base_url"] + "/static/icon-512.png"}}
