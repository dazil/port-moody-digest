import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import pytest

from digest import build, config, discover


@pytest.fixture(scope="module")
def dist(tmp_path_factory):
    patch = pytest.MonkeyPatch()
    out = tmp_path_factory.mktemp("site") / "dist"
    patch.setattr(build, "DIST_DIR", out)
    build.build_site()
    patch.undo()
    return out


def test_sitemap_lists_only_built_indexable_pages(dist):
    base = config.load_site()["base_url"]
    urls = [e.text for e in ET.parse(dist / "sitemap.xml").iter() if e.tag.endswith("loc")]
    assert f"{base}/" in urls and f"{base}/decisions/" in urls and len(urls) == len(set(urls))
    for url in urls:
        path = url.removeprefix(base + "/")
        page = (dist / path / "index.html" if path.endswith("/") or not path else dist / path).read_text(encoding="utf-8")
        assert "noindex" not in page.split("</head>")[0] and f'rel="canonical" href="{url}"' in page


def test_every_page_has_a_title_description_and_valid_structured_data(dist):
    for page in dist.rglob("*.html"):
        head = page.read_text(encoding="utf-8").split("</head>")[0]
        assert re.search(r"<title>[^<]{10,}</title>", head), page
        assert re.search(r'name="description" content="[^"]{20,}"', head), page
        for block in re.findall(r'ld\+json">(.*?)</script>', head):
            json.loads(block)


def test_feeds_are_well_formed(dist):
    for name in ("feed.xml", "decisions.xml"):
        ET.parse(dist / name)


def test_calendar_lines_are_folded_and_escaped():
    site = {"base_url": "https://d.example", "name": "Digest", "municipality": "Town"}
    start = datetime(2027, 1, 13, 3, 0, tzinfo=timezone.utc)
    text = discover.calendar(site, [{"id": "a", "name": "Council; é" * 12, "dt": start, "location": "Hall, 1 Road"}], start)
    assert all(len(line.encode()) <= 75 for line in text.split("\r\n"))
    assert "LOCATION:Hall\\, 1 Road" in text and "DTSTART:20270113T030000Z" in text


def test_search_index_links_resolve_and_leave_out_police(dist):
    rows = json.loads((dist / "search.json").read_text(encoding="utf-8"))
    assert {"City service", "Council decision", "Council agenda"} <= {r["k"] for r in rows}
    assert "Police releases" not in {r["k"] for r in rows}
    pages = {}
    for r in rows:
        if r["u"].startswith("http"):
            continue
        path, _, anchor = r["u"].partition("#")
        page = pages.setdefault(path, (dist / path).read_text(encoding="utf-8"))
        assert f'id="{anchor}"' in page


def test_written_input_deadline_is_seven_hours_before_council(dist):
    rules = config.load_services()["input"]
    data = build.gather()
    council = [m for m in data["upcoming"] if m["name"] in rules["meetings"] and not m["closed"]]
    for m in council:
        assert "Have your say" in (dist / "meetings" / m["id"] / "index.html").read_text(encoding="utf-8")
    seven = [m for m in council if (m["local"].hour, m["local"].minute) == (19, 0)]
    if seven:
        assert "by <strong>noon on" in (dist / "have-your-say" / "index.html").read_text(encoding="utf-8")


def test_external_links_open_in_a_new_tab_and_internal_ones_do_not(dist):
    base = config.load_site()["base_url"]
    for page in dist.rglob("*.html"):
        for tag in re.findall(r"<a\s[^>]*>", page.read_text(encoding="utf-8")):
            href = re.search(r'href="([^"]*)"', tag)[1]
            external = href.startswith("http") and not href.startswith(base)
            assert ('target="_blank"' in tag) == external, (page, tag)
