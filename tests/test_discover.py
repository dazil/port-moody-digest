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
