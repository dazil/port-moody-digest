import yaml

from . import CONFIG_DIR

VALID_TYPES = {"rss", "escribe", "highlights", "events", "sd43"}
VALID_PERMISSIONS = {"granted", "not-required", "pending", "unreviewed"}


def load_site() -> dict:
    return yaml.safe_load((CONFIG_DIR / "site.yml").read_text(encoding="utf-8"))


def load_services() -> dict:
    return yaml.safe_load((CONFIG_DIR / "services.yml").read_text(encoding="utf-8"))


def load_sources() -> list[dict]:
    sources = yaml.safe_load((CONFIG_DIR / "sources.yml").read_text(encoding="utf-8"))["sources"]
    seen = set()
    for s in sources:
        for field in ("id", "name", "homepage", "type", "url", "section", "permission", "terms"):
            if not s.get(field):
                raise ValueError(f"source {s.get('id', '?')!r} is missing {field!r}")
        if s["id"] in seen:
            raise ValueError(f"duplicate source id {s['id']!r}")
        seen.add(s["id"])
        if s["type"] not in VALID_TYPES:
            raise ValueError(f"source {s['id']!r}: unknown type {s['type']!r}")
        if s["permission"] not in VALID_PERMISSIONS:
            raise ValueError(f"source {s['id']!r}: unknown permission {s['permission']!r}")
        s.setdefault("enabled", False)
        s.setdefault("filter", "all")
        s.setdefault("mode", "merge")
    return sources
