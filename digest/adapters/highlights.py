"""The City's own post-meeting "Council Highlights" page.

Each highlight links to the agenda item it is about, so decisions can be
attached to items without guessing. The City's wording is used as the source
for a decision summary and is quoted briefly with a link; it is not republished.
"""

import re
from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup

from .escribe import _text


def parse(page: str) -> dict[str, dict[str, dict]]:
    """Return {meeting_id: {item_key: {"title", "text"}}}."""
    soup = BeautifulSoup(page, "html.parser")
    out: dict[str, dict[str, dict]] = {}
    for li in soup.find_all("li"):
        link = li.find("a", href=re.compile(r"escribemeetings\.com/Meeting\.aspx", re.I))
        if link is None:
            continue
        query = {k.lower(): v[0] for k, v in parse_qs(urlsplit(link["href"]).query).items()}
        meeting_id, item = query.get("id"), query.get("item")
        if not meeting_id or not item:
            continue
        title = " ".join(link.get_text().split())
        text = _text(li)
        if not title or len(text) <= len(title) + 5:
            continue
        out.setdefault(meeting_id.lower(), {})[item] = {"title": title, "text": text}
    return out
