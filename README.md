# Port Moody Digest

## Purpose

A free, open-source, automated digest for Port Moody, BC. It gathers City notices, council
meeting schedules, police releases, weather alerts, community posts and headlines from local
reporting into one static website, and credits every source.

The centre of the site is council meetings: a page per meeting listing every agenda item with the
staff recommendation as written, links to documents and video, the City's published decisions, and
plain-language AI summaries that are published only if they pass automated checks against the
City's own text.

It is a digest, not a newsroom. News, police and community headlines are shown exactly as published
with the publisher, byline, date and a link; they are never rewritten or summarized. The code is
city-agnostic: another municipality can run it by replacing the two files in `config/`.

Background research and the full phased plan are in
[`docs/reports/Port Moody automated news plan.md`](docs/reports/Port%20Moody%20automated%20news%20plan.md).

## Tech Stack

- Python 3.11+ (feedparser, httpx, BeautifulSoup, PyYAML, Jinja2, python-dateutil)
- Anthropic API (Claude) for meeting summaries; optional
- Flat JSON files in `data/`, committed to git as the audit trail
- Static HTML output in `dist/` (no JavaScript, no database)
- GitHub Actions for scheduling; GitHub Pages for hosting

## Environment Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

Environment variables:

- `ANTHROPIC_API_KEY` – optional. Enables AI summaries of council agendas and decisions. Without it
  everything else works and meeting pages show the City's wording only. In GitHub Actions, add it as
  a repository secret of the same name.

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

- `config/site.yml` – site name, owner, timezone, crawler user agent, local keywords, sections, and
  the `ai` block (on/off, model, effort, maximum model calls per run).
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
- **Meeting summaries are checked, not trusted.** `digest/verify.py` rejects a summary unless its
  quotes appear word for word in the City's text and its numbers, names and outcome words do too.
  Rejected summaries are kept in `data/meetings/*.json` with the reason, and not shown.
- **Summaries are regenerated only when the agenda text changes** (input hash), so re-runs cost nothing.
- **Staff reports and minutes PDFs are not read.** Downloads from the eSCRIBE portal sit behind a
  browser check, and the City calendar refuses the crawler, so summaries are written from the agenda
  page text only, which is often thin. Ask the City for document access when requesting permission.
- **Decisions come from the City's Council Highlights page**, which covers Regular Council meetings
  only; committee meetings have no decisions shown.
- Built so far: headlines and links, a 12-month meeting archive with agenda items, decisions and
  summaries. Not built yet: events, development applications, volunteer directory, newsletter,
  summaries from staff reports or video transcripts.

---
Documented: 2026-12-05
Last verified: 2026-12-05
Status: experimental
