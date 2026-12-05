# Port Moody Digest

## Purpose

A free, open-source, automated digest for Port Moody, BC. It gathers City notices, council
meeting schedules, police releases, weather alerts, community posts and headlines from local
reporting into one static website, and credits every source.

It is a digest, not a newsroom. Headlines are shown exactly as published with the publisher,
byline, date and a link; nothing is copied, rewritten or summarized. The code is city-agnostic:
another municipality can run it by replacing the two files in `config/`.

Background research and the full phased plan are in
[`docs/reports/Port Moody automated news plan.md`](docs/reports/Port%20Moody%20automated%20news%20plan.md).

## Tech Stack

- Python 3.11+ (feedparser, httpx, PyYAML, Jinja2, python-dateutil)
- Flat JSON files in `data/`, committed to git as the audit trail
- Static HTML output in `dist/` (no JavaScript, no database)
- GitHub Actions for scheduling; GitHub Pages for hosting

## Environment Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

No environment variables, API keys or external services are needed.

## Running Locally

```bash
.venv/bin/python -m digest run                 # fetch all sources, then build dist/
.venv/bin/python -m digest fetch               # update data/ only
.venv/bin/python -m digest fetch --only police # one source
.venv/bin/python -m digest build               # render dist/ from data/ (no network)
.venv/bin/pytest -q
python3 -m http.server -d dist 8000            # preview at http://localhost:8000
```

## Configuration

- `config/site.yml` – site name, owner, timezone, crawler user agent, local keywords, sections.
  **Before launch, fill in `owner.name`, `owner.contact_url`, `repo_url` and `base_url`.**
- `config/sources.yml` – the source registry. Each source has an `enabled` flag, a `permission`
  status and a `terms` note; all of it is shown on the public Sources page.

To add a source, add an entry to `sources.yml`. To include a source that is waiting on permission,
set `enabled: true` and `permission: granted` once consent is in writing.

## Deployment

`.github/workflows/update.yml` runs hourly: it runs the tests, fetches sources, commits any change
in `data/`, and, once publishing is switched on, deploys `dist/` to GitHub Pages. The repo is private
and the site is not published yet. To publish: make the repo public, set Settings → Pages → Source to
"GitHub Actions", and add the repository variable `DEPLOY_PAGES` = `true`.

## Notes

- **Sources that are switched off on purpose:** Tri-Cities Dispatch (its terms ban aggregating and
  deep linking without written consent), Daily Hive, The Province, CTV and CBC. Do not enable the
  Dispatch or Daily Hive without written permission.
- **Terms still to read before launch:** sources marked `permission: unreviewed` (Global, CityNews,
  The Tyee, BIV, Storeys, Vancouver Is Awesome).
- **Permission requests to send:** Tri-Cities Dispatch, Freshet News (for future summaries), City of
  Port Moody (summaries of web content and council documents), Community Volunteer Connections.
- The crawler obeys robots.txt and crawl delays; a source it is not allowed to read is skipped and
  reported, never worked around.
- The eSCRIBE meeting endpoint is undocumented and may change without notice. The same adapter
  should work for Coquitlam and Port Coquitlam.
- A run fails only if more than half the sources fail; single failures show as warnings and on the
  Sources page.
- GitHub disables scheduled workflows after 60 days without repository activity; the hourly data
  commits normally prevent that.
- Built so far: Phase 1 of the plan (headlines, links, meeting calendar). Not built yet: council
  agenda previews and recaps (AI summaries with citations), events, volunteer directory, newsletter.

---
Documented: 2026-12-05
Last verified: 2026-12-05
Status: experimental
