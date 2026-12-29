"""Polite HTTP: honest user agent, robots.txt, crawl delays, conditional GET."""

import time
import urllib.robotparser
from urllib.parse import urlsplit

import httpx

from . import store


class Blocked(Exception):
    """robots.txt does not allow this fetch."""


class Fetcher:
    def __init__(self, user_agent: str, min_delay: float = 2.0, cache_name: str = "http_cache"):
        self.user_agent = user_agent
        self.min_delay = min_delay
        self.cache_name = cache_name
        self.cache: dict = store.load_state(cache_name)
        self._robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}
        self._last_hit: dict[str, float] = {}
        self.client = httpx.Client(
            headers={"User-Agent": user_agent},
            follow_redirects=True,
            timeout=30.0,
        )

    # -- robots ------------------------------------------------------------
    def _robots_for(self, url: str):
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = self.client.get(origin + "/robots.txt")
                if r.status_code >= 500:
                    rp.disallow_all = True        # server trouble: stay away
                elif r.status_code >= 400:
                    rp.allow_all = True           # no robots.txt: no restrictions stated
                else:
                    rp.parse(r.text.splitlines())
            except httpx.HTTPError:
                rp.disallow_all = True
            self._robots[origin] = rp
        return self._robots[origin]

    def _wait(self, url: str) -> None:
        host = urlsplit(url).netloc
        rp = self._robots_for(url)
        delay = self.min_delay
        try:
            crawl_delay = rp.crawl_delay(self.user_agent)
        except Exception:
            crawl_delay = None
        if crawl_delay:
            delay = max(delay, float(crawl_delay))
        elapsed = time.monotonic() - self._last_hit.get(host, 0.0)
        if host in self._last_hit and elapsed < delay:
            time.sleep(delay - elapsed)
        self._last_hit[host] = time.monotonic()

    def _check(self, url: str) -> None:
        if not self._robots_for(url).can_fetch(self.user_agent, url):
            raise Blocked(f"robots.txt disallows {url}")
        self._wait(url)

    # -- requests ----------------------------------------------------------
    def get(self, url: str, conditional: bool = True) -> bytes | None:
        """Return the body, or None if the server says it has not changed."""
        self._check(url)
        headers = {}
        cached = self.cache.get(url, {}) if conditional else {}
        if cached.get("etag"):
            headers["If-None-Match"] = cached["etag"]
        if cached.get("last_modified"):
            headers["If-Modified-Since"] = cached["last_modified"]
        r = self.client.get(url, headers=headers)
        if r.status_code == 304:
            return None
        r.raise_for_status()
        entry = {k: v for k, v in (("etag", r.headers.get("ETag")),
                                   ("last_modified", r.headers.get("Last-Modified"))) if v}
        if not conditional:
            return r.content
        if entry:
            self.cache[url] = entry
        else:
            self.cache.pop(url, None)
        return r.content

    def post_json(self, url: str, payload: dict) -> dict:
        self._check(url)
        r = self.client.post(url, json=payload)
        r.raise_for_status()
        return r.json()

    def post_form(self, url: str, fields: dict) -> dict:
        self._check(url)
        r = self.client.post(url, data=fields)
        r.raise_for_status()
        return r.json()

    def close(self) -> None:
        store.save_state(self.cache_name, self.cache)
        self.client.close()
