# Official / government data sources for Port Moody, BC and programmatic access (state as of 2026-12-05)

Method note: every URL marked **VERIFIED** was fetched live on 2026-12-05 with `curl` (desktop Chrome User-Agent, no cookies, no JS) and returned the stated status/content type. **BLOCKED** = fetched and refused (HTTP 403 / Cloudflare challenge). **NOT VERIFIED** = not fetched, or fetched with an inconclusive result. "No feed found" means the common paths I tried (`/feed`, `/rss`, links in page HTML) failed; it does not prove none exists.

---

## 1. City of Port Moody (portmoody.ca and its sub-systems)

### Takeaway
The City has more machine-readable surface than expected: a working RSS feed of all news/notices (685 items), an unauthenticated eSCRIBE JSON endpoint for meetings with direct PDF/HTML agenda links, directly downloadable council video MP4s on the iSi Live CDN, and an ArcGIS Hub open-data portal with DCAT/RSS catalogue feeds and a live development-applications FeatureServer. The main caveat is licensing: open data is under an OGL-style licence, but the website itself carries an "express written consent" copyright statement, so news/notice text should be summarised and linked, not republished.

### Cited Findings

**Platform and crawl rules**
- Main site is Umbraco (uSkinned theme; `class="usn"`, `/umbraco/` in robots.txt). robots.txt disallows only `/bin/ /config/ /install/ /umbraco/ /views/ /police/` and lists a sitemap; no crawl-delay, no bot-specific blocks. VERIFIED — [robots.txt](https://www.portmoody.ca/robots.txt)
- Sitemap returns 971 URLs, 685 of them under `/news-notices-and-community-matters/posts/`. VERIFIED — [sitemap.xml](https://www.portmoody.ca/sitemap.xml) (robots.txt advertises `https://www.portmoody.ca/sitemap-xml/`)
- No anti-bot challenge was encountered on any portmoody.ca page fetched with a browser UA. — [portmoody.ca](https://www.portmoody.ca/)
- Old iCreate-style paths (`/en/news/index.aspx`, `/modules/news/rss.aspx`, `/en/rss/news.aspx`) all return 404; any older documentation pointing at them is stale. VERIFIED 404 — [example](https://www.portmoody.ca/modules/news/rss.aspx)

**News releases, notices, "community matters"**
- RSS 2.0 feed: `https://www.portmoody.ca/news-notices-and-community-matters/rss/` — HTTP 200, `text/xml`, 685 `<item>`s going back to 2017/2018, newest item dated 4 Dec 2026 ("Snow and ice removal: Who is responsible for what?"). VERIFIED — [RSS feed](https://www.portmoody.ca/news-notices-and-community-matters/rss/)
- Feed quirks seen in the live feed: channel `<title>` is empty; each `<description>` contains only a "Continue reading" link (no body text), so the article page must be fetched for content; `<pubDate>` is non-RFC-822 (`Fri, 04 December 2026 12:00:00`, full month name, no timezone, always 12:00:00), so a lenient date parser is needed and time-of-day is meaningless. — [RSS feed](https://www.portmoody.ca/news-notices-and-community-matters/rss/)
- The feed mixes news, statutory notices and "community matters" (e.g. "Notice of Consideration of City of Port Moody Council Procedure Bylaw Amendment – December 8, 2026" appears alongside news items). — [RSS feed](https://www.portmoody.ca/news-notices-and-community-matters/rss/)
- HTML landing page: [news-notices-and-community-matters](https://www.portmoody.ca/news-notices-and-community-matters/) (VERIFIED 200). Update frequency observed: several posts per week (4 Dec, 3 Dec, 24 Nov 2026 in the newest items).

**Public notices / public hearings**
- Statutory public notices (Community Charter / Local Government Act, per the City's Public Notice Bylaw) are posted as accordion items on one HTML page; scrape-only (also surfaced as posts in the RSS feed). VERIFIED — [Public Notices](https://www.portmoody.ca/city-government/council/public-notices/)
- Public hearing and planning notices page: VERIFIED 200, HTML only — [Public Hearing and Planning Notices](https://www.portmoody.ca/business-development-and-planning/development/public-hearing-and-planning-notices/); general info at [Public Hearing Information](https://www.portmoody.ca/city-government/council/public-hearing-information/) (in sitemap, not fetched).

**Council and committee meetings: agendas, minutes, video**
- Platform is **eSCRIBE** (Diligent) at `https://pub-portmoody.escribemeetings.com/`, with video via the **iSi Live** player. The City's own "meetings page" is `https://ecalendar.portmoody.ca/meetings` (GovStack Events), which links through to eSCRIBE. The City's YouTube channel is not used for council meetings. VERIFIED — [eSCRIBE portal](https://pub-portmoody.escribemeetings.com/), [Council Meetings page](https://www.portmoody.ca/city-government/council/council-meetings/)
- eSCRIBE robots.txt only blocks PetalBot (`User-agent: PetalBot / Disallow: /`). VERIFIED — [robots.txt](https://pub-portmoody.escribemeetings.com/robots.txt)
- **Unauthenticated JSON endpoint (undocumented, the one the calendar UI uses):** `POST https://pub-portmoody.escribemeetings.com/MeetingsCalendarView.aspx/GetCalendarMeetings` with header `Content-Type: application/json` and body `{"calendarStartDate":"2026-11-01","calendarEndDate":"2026-12-31"}` returned 23 meetings. Fields: `ID, MeetingName, StartDate, EndDate, Description, Url, Location, MeetingType, HasAgenda, MeetingDocumentLink[], HasLiveVideo, HasVideo, MeetingPassed, ...`. VERIFIED — [endpoint](https://pub-portmoody.escribemeetings.com/MeetingsCalendarView.aspx/GetCalendarMeetings)
- `MeetingDocumentLink` gives typed documents per meeting: agenda cover PDF and agenda PDF at `/FileStream.ashx?DocumentId=NNNNN`, HTML agenda at `/Meeting.aspx?Id=<GUID>&Agenda=Agenda&lang=English`, and video at `./Players/ISIStandAlonePlayer.aspx?Id=<GUID>`. HTML agenda page fetched OK (200, 153 KB). VERIFIED — [sample HTML agenda, Regular Council 10 Nov 2026](https://pub-portmoody.escribemeetings.com/Meeting.aspx?Id=371af2ff-6681-4f82-8275-29330a16e7c5&Agenda=Agenda&lang=English)
- Meeting types returned for Nov–Dec 2026: Regular Council, Special Council, Special Council (to Close), Council in Committee, Council Standing Committee, Finance Committee, City Initiatives and Planning Committee, Strategic Priorities Committee, Governance and Legislation Committee, Land Use Committee, Youth Focus Committee. Next Regular Council: 8 Dec 2026, 7pm. — [endpoint](https://pub-portmoody.escribemeetings.com/MeetingsCalendarView.aspx/GetCalendarMeetings)
- A sibling method `PastMeetings` returned HTTP 500 with my guessed parameters; year listing exists as HTML at `https://pub-portmoody.escribemeetings.com/?Year=2026` (linked by the City). — [list of Council Meetings](https://pub-portmoody.escribemeetings.com/?Year=2026)
- **Video files are plain MP4s on the iSi Live CDN:** `https://video.isilive.ca/portmoody/2026-11-24.mp4` returned HTTP 206 `video/mp4` to a range request (pattern `YYYY-MM-DD.mp4`, taken from the City's own link `ISIStandAlonePlayer.aspx?ClientId=portmoody&FileName=2026-11-24.mp4`). VERIFIED — [MP4](https://video.isilive.ca/portmoody/2026-11-24.mp4)
- Captions/transcripts: the iSi player script contains closed-caption code paths (`initialize_captions`, `cc_stream`), but a guessed sidecar (`.mp4.vtt`) returned 404 and I found no transcript download. — [isi_player.js](https://video.isilive.ca/cdn/isi_player.js)
- The City states recordings are available "after 3pm on the day following the meeting", livestream has up to 90 s delay, Council "meets two to four times a month on Tuesday evenings", and meetings also run as Zoom webinars. — [Council Meetings](https://www.portmoody.ca/city-government/council/council-meetings/)
- Annual council meeting schedule is a PDF in the City's eDocs system: `https://www.portmoody.ca/eDocs/get?docnumber=666999` (link taken from the page; NOT fetched). eDocs documents are also served from `portmoody-edocs.ghdcdn.com`. — [Council Meetings](https://www.portmoody.ca/city-government/council/council-meetings/)
- "Council Highlights" page (staff-written meeting summaries) exists, HTML only, 269 KB. VERIFIED 200 — [Council Highlights](https://www.portmoody.ca/city-government/council/council-meetings/council-highlights/)

**Events calendar**
- `https://calendar.portmoody.ca/` redirects to `https://ecalendar.portmoody.ca/`, which is **GovStack Events** (GHD Digital, formerly eSolutionsGroup). VERIFIED — [ecalendar](https://ecalendar.portmoody.ca/)
- ecalendar robots.txt: allows `/*/Index, /*/Month, /*/Week, /*/Advanced, /*/List` but disallows the same paths with query strings, `/*/Results?*`, `/ReCaptcha*`, and sets **`Crawl-delay: 15`**. VERIFIED — [robots.txt](https://ecalendar.portmoody.ca/robots.txt)
- No RSS/iCal link was found in the calendar HTML, and guessed `/RSS`, `/default/RSS`, `/default/iCal` returned 404. Treat as HTML-scrape only (respect the 15 s crawl delay) unless a per-event iCal export is found in a browser. — [ecalendar](https://ecalendar.portmoody.ca/)

**Engage Port Moody**
- `https://engage.portmoody.ca/` is **Granicus EngagementHQ** (formerly Bang the Table): page source references `engagementhq.com`, `ehq-production-canada`, `granicus_sso`. VERIFIED — [Engage Port Moody](https://engage.portmoody.ca/)
- Project list is server-rendered HTML at `/projects` (e.g. "2524-2528 St. Johns Street OCP amendment…", "2901-2909 St. George Street rezoning…", "38 Shoreline Circle", "Coronation Park (3)"), with Published/Archived filters. VERIFIED — [All Projects](https://engage.portmoody.ca/projects)
- `/robots.txt` returns 404, `/sitemap.xml` returns an empty `<hash>` document, `/api/v2/projects` returns 404, `/projects.rss` redirects to a 404 page. No public feed or API found; HTML scrape only. — [engage.portmoody.ca](https://engage.portmoody.ca/)

**Open data / GIS**
- Open Data Portal `https://data.portmoody.ca/` is an **Esri ArcGIS Hub** site. VERIFIED — [data.portmoody.ca](https://data.portmoody.ca/)
- Catalogue feeds: DCAT-US JSON `https://data.portmoody.ca/api/feed/dcat-us/1.1.json` (160 entries), RSS `https://data.portmoody.ca/api/feed/rss/2.0`, and OGC search API `https://data.portmoody.ca/api/search/v1/collections/dataset/items?limit=100`. All VERIFIED 200 — [DCAT feed](https://data.portmoody.ca/api/feed/dcat-us/1.1.json)
- Datasets expose CSV / Shapefile ZIP / GeoJSON / KML downloads plus ArcGIS GeoServices REST (`services9.arcgis.com/XMHGoEc3tdJ8TphG/...`). Titles include Business Directory, Business Licences, Building Permits, Bylaw Tickets, Fire Rescue Incidents, Dog Licences, Zoning, OCP Land Use, Heritage Properties, Parcels, council expenses by member, Recreation Programs. — [DCAT feed](https://data.portmoody.ca/api/feed/dcat-us/1.1.json)
- **Freshness is poor for most datasets**: by the catalogue `modified` field, only "Council Community Expenses" (2026-07-09) and "Site Structure Address Point" (2026-05-14) changed in 2026; Business Directory/Licences 2025-02-27; Fire Rescue Incidents and Building Permits 2019-06; Bylaw Tickets 2021-10. (The `modified` field reflects item metadata and may understate live-service edits.) — [DCAT feed](https://data.portmoody.ca/api/feed/dcat-us/1.1.json)
- **Development applications**: the City's "Current development applications map" is an ArcGIS Web AppViewer whose config points at `https://services9.arcgis.com/XMHGoEc3tdJ8TphG/arcgis/rest/services/Development_Applications_and_Milestones_3_WFL1/FeatureServer/0` (and `/1`). A `query?where=1=1&outFields=*&f=json` call succeeded without a token; fields: `Folder_Number, Address, Type, Project_Number, Applicant, Application_Date, Subject, Purpose, File_Manager, Folder_Status, Folder_Completion_Date, ...` (sample: SA000064, 832 Ballantrae Crt, SUBDIVISION, ACTIVE). VERIFIED — [FeatureServer layer](https://services9.arcgis.com/XMHGoEc3tdJ8TphG/arcgis/rest/services/Development_Applications_and_Milestones_3_WFL1/FeatureServer/0), [City page](https://www.portmoody.ca/business-development-and-planning/development/current-development-applications/)
- The City says new applications are added to the map "once the application and supporting documents have been reviewed by staff and determined to be complete", and that significant applications are also posted on Engage Port Moody. — [Current Development Applications](https://www.portmoody.ca/business-development-and-planning/development/current-development-applications/)
- **Licence**: "Open Government Licence – Port Moody", based on OGL-BC v2.0; permits copying, modifying, publishing and commercial use; required attribution statement: **"Contains information licensed under the Open Government Licence – Port Moody."**; excludes personal information, third-party rights and City names/crests/logos; no endorsement implied. VERIFIED — [Open Data Terms of Use](https://www.portmoody.ca/city-government/open-data-portal/open-data-terms-of-use/)

**Website copyright (applies to news, notices, pages – not open data)**
- The City's Privacy page states: "This website is the property of the City of Port Moody and its contents are protected by copyright. Material available on these web pages ... is intended for research and private use only. You must have the express written consent of the City to reuse, transmit, duplicate, or otherwise distribute any material from these web pages." VERIFIED — [Privacy / Copyright](https://www.portmoody.ca/city-government/privacy/)

**Bylaws, careers, roadwork, other pages**
- Bylaws: single long HTML page with anchors per bylaw, PDFs in eDocs. VERIFIED 200, scrape only — [Bylaws](https://www.portmoody.ca/city-government/bylaws-and-policies/bylaws/)
- Job postings: external careers portal `https://careers.portmoody.ca/cl3/xweb/Xweb.asp?clid=56828&page=joblisting` (classic-ASP "xweb" applicant-tracking system; vendor not identified; NOT fetched). — [Careers](https://www.portmoody.ca/city-government/careers/)
- Road closures/construction: one HTML page of accordion items (e.g. Dewdney Trunk Rd full closure from 6 Oct 2026 for ~4 months for a Metro Vancouver water main) plus an embedded Google My Maps map (`mid=z6OhKfS2Vl1Y.k_6wTR1tOKF0`; My Maps normally permits KML export, NOT tested). VERIFIED page — [Roadwork and Construction](https://www.portmoody.ca/resident-services/roads-traffic-and-construction/roadwork-and-construction/)
- Advisory bodies: [council-advisory-bodies](https://www.portmoody.ca/city-government/council-advisory-bodies/arts-and-business-council/) pages exist; committee meetings appear in the eSCRIBE feed above.
- Port Moody Fire Rescue has no separate site or feed: section of the city site, plus Facebook `PortMoodyFireRescue`; the open-data "Fire Rescue Incidents" layer was last modified 2019. — [Fire Rescue](https://www.portmoody.ca/resident-services/fire-rescue/), [DCAT feed](https://data.portmoody.ca/api/feed/dcat-us/1.1.json)

**E-newsletter and social accounts**
- Email subscription form at `/subscribe/` with categories News, Notices, Community Matters (email only; no archive URL found). The print/PDF "Port Moody Focus" newsletter is announced via news posts (fall/winter 2026 edition posted 24 Nov 2026). VERIFIED — [Subscribe](https://www.portmoody.ca/subscribe/), [RSS feed](https://www.portmoody.ca/news-notices-and-community-matters/rss/)
- Social links in the site footer: Facebook `CityofPortMoody`, Instagram `cityofpomo`, LinkedIn `city-of-port-moody`, YouTube channel `UCTruElsUV-EW0nV_UU4n_Vw`, **Bluesky `cityofportmoody.bsky.social`**. No X/Twitter link appears on the homepage. — [portmoody.ca homepage](https://www.portmoody.ca/)
- Bluesky has a native RSS feed: `https://bsky.app/profile/cityofportmoody.bsky.social/rss` returned 200 XML, latest post 4 Dec 2026. VERIFIED — [Bluesky RSS](https://bsky.app/profile/cityofportmoody.bsky.social/rss)
- YouTube Atom feed works (`https://www.youtube.com/feeds/videos.xml?channel_id=UCTruElsUV-EW0nV_UU4n_Vw`) but the newest video is from April 2025, i.e. the channel is low-volume explainer content. VERIFIED — [YouTube feed](https://www.youtube.com/feeds/videos.xml?channel_id=UCTruElsUV-EW0nV_UU4n_Vw)

### Inferences
- A minimal City pipeline needs three polls: the news RSS (then fetch each article page), the eSCRIBE `GetCalendarMeetings` POST (then agenda PDF/HTML), and the development-applications FeatureServer. All three worked without keys or cookies.
- Council video MP4s being directly downloadable makes self-transcription feasible; no official transcript source was found, so transcript accuracy would be the site's own responsibility.
- Because the website copyright statement requires written consent for reuse, the safest posture is facts + short quotes + link/credit for web content, and asking the City's communications office for written permission; only the open-data portal content is clearly licensed for republication.
- The eSCRIBE JSON endpoint and iSi MP4 URL pattern are undocumented implementation details and could change without notice.

### Gaps
- Facebook, Instagram and LinkedIn accounts were not fetched (login walls; no official feeds) — only their URLs on the City site were confirmed.
- Careers portal vendor/feed, the My Maps KML export, and the eDocs PDF endpoints were not tested.
- Whether GovStack Events exposes per-event iCal files could not be determined without a JS-capable browser.
- No machine-readable source of council votes/minutes text other than eSCRIBE PDFs/HTML was identified; whether post-meeting minutes appear as a `MeetingDocumentLink` type "Minutes" was not confirmed (only Agenda/AgendaCover/Video types were seen in the Nov–Dec 2026 window).

---

## 2. Other Port Moody civic bodies (police, library, museum, arts centre)

### Takeaway
Port Moody Police has a working RSS feed on the same Umbraco pattern as the City; the library, museum and PoMoArts have no usable feeds and are scrape-only. No interactive PMPD crime map was found — crime statistics are an annual PDF.

### Cited Findings
- **Port Moody Police Department** — site is `https://www.portmoodypolice.com/` (portmoodypolice.ca meta-refreshes to it); same Umbraco/uSkinned build as the City. robots.txt disallows only system folders. VERIFIED — [portmoodypolice.com](https://www.portmoodypolice.com/), [robots.txt](https://www.portmoodypolice.com/robots.txt)
- PMPD RSS: `https://www.portmoodypolice.com/news/rss/` — 200 `text/xml`, 53 items, newest 4 Dec 2026 ("Police investigate back-to-back arsons", "Police arrest alleged buy & sell thief"); 24 Nov 2026 "Police investigate election sign vandalism". Same date-format quirk as the City feed. VERIFIED — [PMPD RSS](https://www.portmoodypolice.com/news/rss/)
- PMPD media releases HTML: [news/media-releases](https://www.portmoodypolice.com/news/media-releases/) (VERIFIED 200). Sitemap: [sitemap-xml](https://www.portmoodypolice.com/sitemap-xml/) (VERIFIED).
- PMPD crime statistics page offers only a PDF, "2025 Crime Statistics Report (2026 07 28)"; no crime map or dataset. VERIFIED — [Crime Statistics](https://www.portmoodypolice.com/news-and-statistics/crime-statistics/)
- PMPD social: Facebook `PortMoodyPoliceDepartment`, Instagram `Portmoodypd`, X `portmoodypd` (links on site; not fetched). — [portmoodypolice.com](https://www.portmoodypolice.com/)
- **Port Moody Public Library** — `https://portmoodylibrary.ca/`, Drupal 11; catalogue on BiblioCommons (`portmoody.bibliocommons.com`). Events listing at `/events` (individual events `/events/NNNN`). `/rss.xml` returns a valid but **empty** RSS channel; `/events/feed` 404; `/robots.txt` 404. Scrape only. VERIFIED — [library events](https://portmoodylibrary.ca/events), [rss.xml](https://portmoodylibrary.ca/rss.xml)
- **Port Moody Station Museum / Heritage Society** — current site is `https://www.pomo.museum/` on Squarespace. Squarespace JSON view works (`https://www.pomo.museum/events?format=json`, 200 JSON) but the events collection returned no upcoming/past items; `?format=rss` returned 400. The old domain's feed (`portmoodymuseum.org/feed/`) returns a PHP fatal error (HTTP 500). VERIFIED — [pomo.museum](https://www.pomo.museum/), [events JSON](https://www.pomo.museum/events?format=json)
- **PoMoArts** — `https://www.pomoarts.ca/` on Webflow (page header shows "Last Published: Wed Dec 02 2026"). Sections `/exhibitions-events`, `/exhibitions-events/events`, `/exhibitions-events/exhibitions`. `/feed` and `/news/rss.xml` 404. Scrape only. VERIFIED — [pomoarts.ca](https://www.pomoarts.ca/)

### Inferences
- PMPD's feed is the only reliable local public-safety feed; police items need editorial care (allegations, names) before automated publication.
- Library/museum/arts events will require per-site HTML scrapers; none of the three sites published terms that I located, so default copyright applies (facts + link).

### Gaps
- No terms-of-use/copyright page was located for PMPD, the library, the museum or PoMoArts.
- Whether the library uses a separate events product with iCal export was not determined.

---

## 3. Regional bodies and neighbours

### Takeaway
TransLink is the richest regional source (public alerts JSON, static GTFS, keyed GTFS-Realtime, Buzzer blog RSS) but has the most restrictive terms; Metro Vancouver runs on SharePoint with an OGL-licensed ArcGIS open-data portal and no news RSS found; Coquitlam (CivicPlus) offers dozens of RSS feeds; Anmore and Tsleil-Waututh have WordPress feeds; the Port of Vancouver sits behind a Cloudflare challenge and explicitly blocks AI crawlers.

### Cited Findings

**TransLink**
- Public (undocumented) alerts JSON used by translink.ca itself: `https://getaway.translink.ca/api/allalerts` — 200 JSON, 269 alerts, fields `routeId, routeLongName, mode, stops, stationName, effect, header, description, alertText, startTime, endTime, lastModified, url`. No key needed. VERIFIED — [allalerts](https://getaway.translink.ca/api/allalerts)
- Other open endpoints seen in page source: `https://getaway.translink.ca/api/webbanneralerts` (200, `[]`), `https://getaway.translink.ca/api/buzzerFeed` (200, WordPress-style JSON of Buzzer posts). VERIFIED — [webbanneralerts](https://getaway.translink.ca/api/webbanneralerts), [buzzerFeed](https://getaway.translink.ca/api/buzzerFeed)
- Official GTFS-Realtime (API key required, free registration): `https://gtfsapi.translink.ca/v3/gtfsrealtime?apikey=…` (trip updates), `/v3/gtfsposition?apikey=…`, `/v3/gtfsalerts?apikey=…`. Documented on TransLink's page; a request with a dummy key returned 403 (so NOT verified with real data). — [GTFS Realtime docs](https://www.translink.ca/about-us/doing-business-with-translink/app-developer-resources/gtfs/gtfs-realtime)
- Static GTFS zip: `https://gtfs-static.translink.ca/gtfs/google_transit.zip` — 206 on range request, valid ZIP. VERIFIED — [GTFS static](https://gtfs-static.translink.ca/gtfs/google_transit.zip)
- The legacy RTTI Open API "is deprecated and is no longer be available." — [App Developer Resources](https://www.translink.ca/about-us/doing-business-with-translink/app-developer-resources)
- Open API terms: 1,000 requests/day per key; TransLink retains all rights; limited revocable licence; mandatory displayed disclaimer: **"Some of the data used in this product or service is provided by permission of TransLink. TransLink assumes no responsibility for the accuracy or currency of the Data used in this product or service."**; commercial users charging fees may face extra terms. — [Open API Terms of Use](https://www.translink.ca/about-us/doing-business-with-translink/app-developer-resources/terms-of-use)
- Website terms: content "may not be copied, imitated, reproduced, republished ... without the express prior written consent of TransLink." — [Terms and Conditions](https://www.translink.ca/terms-and-conditions)
- News: `https://www.translink.ca/news` is HTML (1.1 MB page, no RSS link found). The Buzzer blog has a WordPress RSS feed `https://buzzer.translink.ca/feed/` (200, latest 2 Dec 2026). robots.txt blocks only `/temp/ /upload/ /-/media/Documents/ /profile/` and lists four sitemaps. VERIFIED — [Buzzer feed](https://buzzer.translink.ca/feed/), [robots.txt](https://www.translink.ca/robots.txt)
- West Coast Express page: [schedules-and-maps/west-coast-express](https://www.translink.ca/schedules-and-maps/west-coast-express) (VERIFIED 200; WCE and Millennium Line alerts are included in the alerts feeds by route/mode).

**Metro Vancouver**
- Site is Microsoft SharePoint; robots.txt disallows `/_layouts/`, `/_vti_bin/`, `/current-conditions/`, `/advisory-committees/`, `/SiteAssets/`, `/quick-links/` among others. VERIFIED — [robots.txt](https://metrovancouver.org/robots.txt)
- Media releases: `https://metrovancouver.org/media-room/media-releases` renders its list with JavaScript (static HTML has no items); no RSS found. SharePoint REST is anonymously reachable (`/media-room/_api/web/lists` returned JSON list names) but I did not locate the list holding releases — the `Pages` library holds only templates/section pages. VERIFIED (partial) — [Media Releases](https://metrovancouver.org/media-room/media-releases)
- Board/committee agendas & minutes: [boards/agendas-and-minutes](https://metrovancouver.org/boards/agendas-and-minutes) and [meeting-calendar](https://metrovancouver.org/boards/meeting-calendar) (both VERIFIED 200, JS-rendered). Not eSCRIBE (`pub-metrovancouver.escribemeetings.com` does not resolve). Video is on YouTube `youtube.com/user/MetroVancouver`; Atom feed `https://www.youtube.com/feeds/videos.xml?user=MetroVancouver` VERIFIED 200.
- Open data: ArcGIS Hub `https://open-data-portal-metrovancouver.hub.arcgis.com/` with DCAT feed `…/api/feed/dcat-us/1.1.json` — 126 datasets, licence links point to the portal's "Open Government Licence" page. VERIFIED — [MV DCAT feed](https://open-data-portal-metrovancouver.hub.arcgis.com/api/feed/dcat-us/1.1.json)
- Air quality: page [air-quality-data-and-advisories](https://metrovancouver.org/services/air-quality/air-quality-data-and-advisories) (VERIFIED 200; links to airmap.ca). No advisory feed found; the practical machine-readable alternative is Environment Canada's API (AQHI collections + weather alerts, section 5), since ECCC issues Special Air Quality Statements.
- Metro Vancouver also issues public notices: [media-room/public-notices](https://metrovancouver.org/media-room/Pages/public-notices.aspx) (path from SharePoint API; not fetched).

**School District 43 (Coquitlam)**
- `https://www.sd43.bc.ca/` runs on SchoolBundle (assets from `sb45storage.blob.core.windows.net`); robots.txt disallows only `/chs/`. News at `/news` (JS "Newsfeed" widget); `/news/rss` 404; no RSS found. VERIFIED — [sd43 news](https://www.sd43.bc.ca/news), [robots.txt](https://www.sd43.bc.ca/robots.txt)
- Board agendas/minutes are PDFs on `media.sd43.bc.ca/media/Default/medialib/…` linked from one HTML page. VERIFIED — [Board meeting agendas & minutes](https://www.sd43.bc.ca/board-meeting-agendas-minutes)
- Port Moody elects two SD43 trustees. — [City Elections page](https://www.portmoody.ca/city-government/elections/)

**Fraser Health / Eagle Ridge Hospital**
- News at `https://www.fraserhealth.ca/news` (Sitecore; URLs like `/news/2026/Nov/<slug>`; filter `#sxatags=Media+release`); no RSS found (`/rss/news` → page-not-found). robots.txt contains only a sitemap line; `sitemap.xml` is ~2 MB and can be diffed for new `/news/` URLs. VERIFIED — [news](https://www.fraserhealth.ca/news), [robots.txt](https://www.fraserhealth.ca/robots.txt)
- Eagle Ridge Hospital page: [service directory](https://www.fraserhealth.ca/Service-Directory/Locations/Port-Moody/eagle-ridge-hospital) (VERIFIED 200).
- Live ER wait times: `https://edwaittimes.ca/api/wait-times` returned unauthenticated JSON including "Eagle Ridge Hospital" and "Port Moody UPCC" with `waitTimeMinutes`, `elosMinutes`, `createdAt` (timestamp 2026-12-05). Undocumented endpoint; no terms found. VERIFIED — [edwaittimes API](https://edwaittimes.ca/api/wait-times)

**Vancouver Fraser Port Authority**
- `https://www.portvancouver.com/news-and-media/` and `/feed/` both returned HTTP 403 Cloudflare "Just a moment…" challenges to curl (browser UA and feed-reader UA) and to WebFetch. BLOCKED — [portvancouver.com](https://www.portvancouver.com/news-and-media/)
- robots.txt (reachable) disallows `/` for a long list of AI/crawler agents including `anthropic-ai`, `ClaudeBot`, `GPTBot`, `ChatGPT-User`, `CCBot`, `Google-Extended`, `Applebot-Extended`, `Bytespider`, `Diffbot`, `cohere-ai`, `Meta-ExternalAgent`. VERIFIED — [robots.txt](https://www.portvancouver.com/robots.txt)

**Neighbouring municipalities**
- **Coquitlam** — CivicPlus (CivicEngage). RSS index at `https://www.coquitlam.ca/rss.aspx` lists feeds incl. `RSSFeed.aspx?ModID=1&CID=All-newsflash.xml` (news; VERIFIED 200 XML), `ModID=1&CID=Road-Work-and-Construction-5`, `ModID=63&CID=Public-Notices-35`, `ModID=63&CID=Extreme-Weather-34`, `ModID=58&CID=All-calendar.xml`, and per-body agenda feeds `ModID=65&CID=Regular-Council-9`, `Public-Hearing-11`, etc. Note robots.txt disallows `/RSS.aspx` and `/CivicAlerts.aspx` (the index pages, not `RSSFeed.aspx`) and blocks Baidu/Yandex. Meetings also on eSCRIBE: `https://pub-coquitlam.escribemeetings.com/` and the same `GetCalendarMeetings` POST worked. VERIFIED — [RSS index](https://www.coquitlam.ca/rss.aspx), [robots.txt](https://www.coquitlam.ca/robots.txt), [eSCRIBE](https://pub-coquitlam.escribemeetings.com/)
- **Port Coquitlam** — Drupal site; notices at `/our-government/media-centre/notices` and `/our-government/public-notices`; `/feed/` and `/news` 404, no RSS found; e-news via Mailchimp (`mailchi.mp/portcoquitlam/city-enews`); meetings on eSCRIBE `https://pub-portcoquitlam.escribemeetings.com/` (VERIFIED 200). Standard Drupal robots.txt. — [portcoquitlam.ca](https://www.portcoquitlam.ca/), [media centre](https://www.portcoquitlam.ca/our-government/media-centre)
- **Anmore** — WordPress (Avada); RSS `https://anmore.com/feed/` VERIFIED 200, latest item 1 Dec 2026. — [Anmore feed](https://anmore.com/feed/)
- **Belcarra** — WordPress with The Events Calendar plugin; `https://belcarra.ca/feed/` returned HTTP 500 (`wp_die`), so the feed is disabled/broken; notices at `/public-notices/`, council at `/municipal-hall/council-meetings/` (HTML). The Events Calendar normally exposes `/events/?ical=1` and `/wp-json/tribe/events/v1/events` (NOT tested). — [belcarra.ca](https://belcarra.ca/), [public notices](https://belcarra.ca/public-notices/)

**First Nations**
- **səlilwətaɬ (Tsleil-Waututh Nation)** — `https://twnation.ca/` WordPress; RSS `https://twnation.ca/feed/` VERIFIED 200, latest item 2 Dec 2026. — [TWN feed](https://twnation.ca/feed/)
- **kʷikʷəƛ̓əm (Kwikwetlem First Nation)** — `https://www.kwikwetlem.com/` (ASP.NET "SiteCM" CMS); news at `/news.htm` → `/blog/default.htm` with categories (e.g. Chief-and-Council); `/feed/` 404, no RSS found; scrape only. VERIFIED — [KFN news](https://www.kwikwetlem.com/blog/default.htm)

### Inferences
- For transit alerts, the keyed GTFS-RT alerts feed is the defensible source (documented, licensed, with a required disclaimer); the unauthenticated `getaway.translink.ca` endpoints are convenient but undocumented and not covered by the Open API licence.
- TransLink's 1,000 requests/day cap allows roughly one poll every 90 seconds for a single feed, or every ~5 minutes across three feeds.
- The Port of Vancouver's robots.txt is an explicit opt-out from AI crawlers; an AI-driven news site should not scrape it and should rely on email subscriptions, manual monitoring, or permission.
- Metro Vancouver and SD43 will need headless-browser scraping or reverse-engineering of their JS data calls; Fraser Health can be monitored by sitemap diffing.

### Gaps
- Metro Vancouver: the data endpoint behind the media-release and agenda lists, and the text of its Open Government Licence page, were not retrieved.
- SD43: emergency school-closure channel (district alert banner / social) and any livestream platform for board meetings were not identified.
- Fraser Health, SD43, Coquitlam, Port Coquitlam, Anmore, Belcarra, TWN and KFN website terms/copyright statements were not retrieved; assume all-rights-reserved.
- Port authority news content and terms could not be read at all (blocked).

---

## 4. Province of British Columbia

### Takeaway
Provincial sources are largely API-friendly (BC Gov News RSS by ministry, DriveBC/Open511 JSON, BC Hydro outage JSON, BC Wildfire API, EAO project API, Legislature GraphQL), but BC government *web content* is all-rights-reserved Crown copyright — only BC Data Catalogue items carrying the OGL-BC are openly licensed.

### Cited Findings
- **BC Gov News** — main RSS `https://news.gov.bc.ca/feed` (200, `application/rss+xml`; newest item 30 Nov 2026). Per-ministry feeds follow `https://news.gov.bc.ca/ministries/<slug>/feed`: `local-government-housing-sport-and-culture/feed` and `transportation-and-infrastructure/feed` both VERIFIED 200; `factsheets/feed` VERIFIED 200. Current ministry slugs (from site nav) include `health`, `education-and-child-care`, `environment`, `public-safety-and-solicitor-general`, `energy-mines-and-petroleum-resources`, `indigenous-relations-and-reconciliation`, `finance`. — [BC Gov News feed](https://news.gov.bc.ca/feed), [ministry feed example](https://news.gov.bc.ca/ministries/local-government-housing-sport-and-culture/feed)
- No region/MLA/community feed found: `https://news.gov.bc.ca/regions/port-moody/feed` 404, and the old slug `housing-and-municipal-affairs` 404. robots.txt disallows `/search`, `/subscribe`, `/assets`, `/files`, so keyword search pages should not be crawled — filter the feeds for "Port Moody"/"Tri-Cities" client-side. VERIFIED — [robots.txt](https://news.gov.bc.ca/robots.txt)
- **BC government copyright**: "Copyright © 2026, Province of British Columbia. All rights reserved ... may not be reproduced or redistributed without the prior written permission of the Province"; exceptions for BC Laws (King's Printer Licence), specified news footage (News Footage License), and BC Data Catalogue items under their stated licence. VERIFIED — [BC Copyright page](https://www2.gov.bc.ca/gov/content/home/copyright)
- **Open Government Licence – BC** page: VERIFIED 200 — [OGL-BC](https://www2.gov.bc.ca/gov/content/data/policy-standards/data-policies/open-data/open-government-licence-bc). BC Data Catalogue CKAN API works: `https://catalogue.data.gov.bc.ca/api/3/action/package_search?q=…` (VERIFIED; a `"port moody"` query returned 1 dataset, under the "Elections BC Open Data Licence").
- **DriveBC** — new site JSON `https://www.drivebc.ca/api/events/?format=json` (200, 352 events province-wide; fields `route_display, description, severity, event_type, closed, location, last_updated, next_update, …`); Open511 API `https://api.open511.gov.bc.ca/events?format=json&status=ACTIVE&area_id=drivebc.ca/1` (200; area 1 = Lower Mainland district). A `bbox=` query returned an Open511 server error 1008, so filter by area then by coordinates/road name client-side (Hwy 7A Barnet/St. Johns, Hwy 1). VERIFIED — [DriveBC events API](https://www.drivebc.ca/api/events/?format=json), [Open511](https://api.open511.gov.bc.ca/events?format=json&status=ACTIVE&limit=5&area_id=drivebc.ca/1)
- **BC Hydro outages** — `https://www.bchydro.com/power-outages/app/outages-map-data.json` (200 JSON; fields `municipality, area, cause, numCustomersOut, crewStatusDescription, dateOff, dateOn, lastUpdated, latitude, longitude, polygon`); filter `municipality == "Port Moody"`. Undocumented endpoint used by the outage map; BC Hydro legal/terms page not located (guessed URL 404). VERIFIED — [outages JSON](https://www.bchydro.com/power-outages/app/outages-map-data.json)
- **BC Wildfire Service** — public API `https://wildfiresituation-api.nrs.gov.bc.ca/publicPublishedIncident?pageNumber=1&pageRowCount=N` (200 JSON, 40,618 incident records incl. historical) and ArcGIS layer `https://services6.arcgis.com/ubm4tcTYICKBpist/arcgis/rest/services/BCWS_ActiveFires_PublicView/FeatureServer/0` (200). VERIFIED — [wildfire API](https://wildfiresituation-api.nrs.gov.bc.ca/publicPublishedIncident?pageNumber=1&pageRowCount=2), [ActiveFires layer](https://services6.arcgis.com/ubm4tcTYICKBpist/arcgis/rest/services/BCWS_ActiveFires_PublicView/FeatureServer/0?f=json)
- **EmergencyInfoBC** — WordPress RSS `https://www.emergencyinfobc.gov.bc.ca/feed/` returns 200, but the newest item is dated 8 Mar 2024 and is a template placeholder ("[Arctic Outflow, Winter Storm, Wind and/or Snowfall] Warning Issued for [Locations]. Date."), so the feed appears stale/unreliable. VERIFIED (stale) — [EmergencyInfoBC feed](https://www.emergencyinfobc.gov.bc.ca/feed/)
- **BC Legislature** — site is Drupal 10; an open GraphQL API at `https://lims.leg.bc.ca/graphql` answered anonymous queries (members, constituencies). It lists Rick Glumac as the active member linked to constituency "Port Moody-Coquitlam"; the "Port Moody-Burquitlam" constituency record had no linked members in that query, so the API's constituency linkage needs care. A guessed Hansard RSS URL returned an HTML page, not a feed. VERIFIED (API reachable) — [LIMS GraphQL](https://lims.leg.bc.ca/graphql), [Find MLA by constituency](https://www.leg.bc.ca/members/find-mla-by-constituency)
- **Environmental Assessment Office** — EPIC public API `https://projects.eao.gov.bc.ca/api/public/search?dataset=Project&pageSize=N` returned JSON. VERIFIED — [EPIC API](https://projects.eao.gov.bc.ca/api/public/search?dataset=Project&pageSize=2)
- **BC Energy Regulator** — news at `https://www.bc-er.ca/news-publications/` (200 HTML); `/feed/` 404; no RSS found. — [BCER news](https://www.bc-er.ca/news-publications/)
- **BC CDC** — news at `https://www.bccdc.ca/about/news-stories` (SharePoint, 200 HTML); no RSS found. — [BCCDC news](https://www.bccdc.ca/about/news-stories)
- **Elections BC** — 2026 general local elections hub: `https://elections.bc.ca/local-elections/2026-general-local-elections/` (200). Elections BC administers local campaign financing/advertising rules; disclosure statements for 2026 are due 15 Jan 2027 (late deadline 16 Feb 2027 per the City). — [Elections BC local elections](https://elections.bc.ca/local-elections/2026-general-local-elections/), [City Elections page](https://www.portmoody.ca/city-government/elections/)
- **BC Assessment** — homepage reachable (200); no open API identified; a guessed data-products URL 404'd. — [bcassessment.ca](https://www.bcassessment.ca/)

### Inferences
- BC Gov News releases can be detected by feed and filtered by keyword, but under the Province's copyright notice the text should be summarised/quoted and linked rather than reproduced, unless permission is obtained.
- For emergencies, Environment Canada alerts + DriveBC + BC Hydro + BC Wildfire APIs are more dependable than the EmergencyInfoBC feed, which looked abandoned in feed form.
- Annual BC Assessment roll news (early January) will have to come from BC Assessment's news releases / manual lookup; no bulk free data was found.

### Gaps
- The name of the provincial riding and MLA should be confirmed from leg.bc.ca member pages: I could only establish via the LIMS API that Rick Glumac is an active member tied to a "Port Moody-Coquitlam" record; I did not verify his listing under "Port Moody-Burquitlam" or find a per-member Hansard feed.
- Terms of use for DriveBC/Open511, BC Hydro, BC Wildfire and EPIC APIs were not retrieved (DriveBC data is generally published under OGL-BC via the BC Data Catalogue, but I did not verify that statement live).
- BC Assessment data access/licensing and BCCDC/BCER feed alternatives remain unresolved.

---

## 5. Federal sources

### Takeaway
The MP is Zoe Royer (Liberal, Port Moody—Coquitlam, since 28 April 2025) and her speeches/votes are available as JSON from OpenParliament; Environment Canada offers both a coordinate-based Atom alert feed and a GeoJSON API. Statistics Canada's census site blocks scripted access (security check), though its WDS API host responds.

### Cited Findings
- **MP** — House of Commons XML export lists "Zoe Royer, Port Moody—Coquitlam, British Columbia, Liberal, from 2025-04-28" (person ID 59294); neighbouring riding Coquitlam—Port Coquitlam is Ron McKinnon (Liberal). VERIFIED — [ourcommons members XML](https://www.ourcommons.ca/Members/en/search/XML), [MP page](https://www.ourcommons.ca/members/en/zoe-royer(59294))
- **OpenParliament API** — `https://api.openparliament.ca/politicians/zoe-royer/?format=json` (200; constituency office 2314 St. Johns Street, Port Moody; related endpoints `/speeches/?politician=zoe-royer`, `/votes/ballots/?politician=zoe-royer`, `/bills/?sponsor_politician=zoe-royer`, activity RSS path `/politicians/14950/rss/activity/`). `https://api.openparliament.ca/speeches/?politician=zoe-royer&format=json` returned speeches (latest seen 4 Nov 2026, a statement about Ruth Foster). No API key. VERIFIED — [politician JSON](https://api.openparliament.ca/politicians/zoe-royer/?format=json), [speeches JSON](https://api.openparliament.ca/speeches/?politician=zoe-royer&format=json&limit=2)
- The path `openparliament.ca/politicians/zoe-royer/rss/statements/` 404s; use the `activity_rss_url` given by the API instead (that exact RSS URL was NOT fetched). — [politician JSON](https://api.openparliament.ca/politicians/zoe-royer/?format=json)
- **Environment Canada alerts (Atom, by coordinates)** — `https://weather.gc.ca/rss/alerts/49.283_-122.829_e.xml` returned 200 Atom titled "Pleasantside - Weather Alert - Environment Canada" (Pleasantside is a Port Moody neighbourhood); forecast feed `https://weather.gc.ca/rss/weather/49.283_-122.829_e.xml` also 200. The older `…/rss/battleboard/bc42_e.xml` and `…/rss/city/bc-74_e.xml` URL styles return 404. VERIFIED — [alert feed](https://weather.gc.ca/rss/alerts/49.283_-122.829_e.xml), [weather feed](https://weather.gc.ca/rss/weather/49.283_-122.829_e.xml)
- **MSC GeoMet OGC API** — `https://api.weather.gc.ca/collections/weather-alerts/items?f=json` returns GeoJSON alert polygons with `alert_name_en, alert_text_en, risk_colour_en, publication_datetime, expiration_datetime, feature_name_en, province`; other collections include `aqhi-observations-realtime`, `aqhi-forecasts-realtime`, `aqhi-stations`, `citypageweather-realtime`. VERIFIED — [weather-alerts collection](https://api.weather.gc.ca/collections/weather-alerts/items?f=json&limit=2), [collections](https://api.weather.gc.ca/collections?f=json)
- ECCC data licence page (MSC open data): VERIFIED reachable — [ECCC licence](https://eccc-msc.github.io/open-data/licence/readme_en/). Open Government Licence – Canada: VERIFIED reachable — [OGL-Canada](https://open.canada.ca/en/open-government-licence-canada).
- **Statistics Canada** — the 2021 Census Profile page for Port Moody (DGUID `2021A00055915043`) and the census REST endpoint on `www12.statcan.gc.ca` both returned HTTP 403 "Security Check" to curl and WebFetch. BLOCKED — [census profile URL](https://www12.statcan.gc.ca/census-recensement/2021/dp-pd/prof/details/page.cfm?Lang=E&DGUIDlist=2021A00055915043&GENDERlist=1&STATISTIClist=1&HEADERlist=0)
- The StatCan Web Data Service on `www150.statcan.gc.ca` is reachable (`/t1/wds/rest/getAllCubesListLite` 200 JSON). StatCan Open Licence page: VERIFIED reachable — [WDS](https://www150.statcan.gc.ca/t1/wds/rest/getAllCubesListLite), [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence)
- **DFO** — Area 28 (Burrard Inlet / Indian Arm) recreational fishing page is static HTML (200); fishery notices system at `notices.dfo-mpo.gc.ca/fns-sap/index-eng.cfm` is HTML (the `pg=rss_feed` parameter returned an HTML page, not a feed). VERIFIED (HTML) — [Area 28](https://www.pac.dfo-mpo.gc.ca/fm-gp/rec/tidal-maree/a-s28-eng.html), [Fishery notices](https://notices.dfo-mpo.gc.ca/fns-sap/index-eng.cfm)
- **CMHC** — Housing Market Information Portal reachable (`https://www03.cmhc-schl.gc.ca/hmip-pimh/en`, 200, JS app); data tables index at cmhc-schl.gc.ca (200). No API tested. — [HMIP](https://www03.cmhc-schl.gc.ca/hmip-pimh/en), [CMHC data](https://www.cmhc-schl.gc.ca/professionals/housing-markets-data-and-research/housing-data-statistics-sources-datasets)
- **Represent API (Open North)** resolves Port Moody boundaries/representatives: `https://represent.opennorth.ca/boundaries/?name__icontains=port+moody` returned JSON. VERIFIED — [Represent](https://represent.opennorth.ca/boundaries/?name__icontains=port+moody&format=json)

### Inferences
- OpenParliament is a third-party (non-government) mirror of Hansard; the underlying Hansard is House of Commons content, so credit both OpenParliament and the House of Commons.
- Census data should be downloaded once (bulk CSV from a browser) rather than fetched live, given the StatCan bot wall and the five-year update cycle.
- The GeoMet alerts API plus AQHI collections can also cover Metro Vancouver air-quality events, filling the gap left by Metro Vancouver's lack of a feed.

### Gaps
- canada.ca terms page timed out; exact attribution wording for ECCC, StatCan and OGL-Canada was not extracted (pages reachable but not parsed).
- OpenParliament's own terms/rate limits and the exact activity RSS URL were not verified.
- No CMHC API or municipality-level (Port Moody CSD) endpoint was verified; DFO has no feed that I could find; shellfish closure (CSSP) page URL I tried returned 410.
- Census figures for Port Moody could not be retrieved from StatCan in this session.

---

## 6. Elections: 2026 result, current council, CivicInfo BC

### Takeaway
The 17 October 2026 general local election made Haven Lurbiecki mayor, with councillors Alexandra Chan, Kyla Knowles, Paul Lambert, Amy Lubik, Callan Morrison and Peter Thomasen, serving November 2026 to October 2030. CivicInfo BC could not be accessed programmatically (Cloudflare 403).

### Cited Findings
- "Port Moody's general local election took place on October 17, 2026" to elect one mayor, six councillors and two school trustees; "Elected individuals will serve a four-year term from November 2026 to October 2030." — [City Elections page](https://www.portmoody.ca/city-government/elections/)
- Official results: Mayor **Haven Lurbiecki**; Councillors **Alexandra Chan, Kyla Knowles, Paul Lambert, Amy Lubik, Callan Morrison, Peter Thomasen**. — [2026 Election Results](https://www.portmoody.ca/city-government/elections/2026-election-results/)
- Turnout 38.97% (10,425 ballots), vs 36.28% (8,989) in 2022 and 38.07% (8,831) in 2018. — [2026 Election Results](https://www.portmoody.ca/city-government/elections/2026-election-results/)
- The Council page confirms the 2026–2030 council photo and describes Lurbiecki as "first elected to City Council in 2022". — [Council](https://www.portmoody.ca/city-government/council/)
- Detailed tallies (advance polls, mail ballots, polling stations) and the Chief Election Officer's declaration are PDFs: `/eDocs/PortMoody?docnumber=681693` and `/eDocs/PortMoody?docnumber=681689` (links from the page; PDFs NOT fetched, so vote counts per candidate and school trustee names are not recorded here). — [2026 Election Results](https://www.portmoody.ca/city-government/elections/2026-election-results/)
- Key dates published by the City: nominations 1–11 Sep 2026; advance voting 7 and 10 Oct 2026; disclosure statement deadline 15 Jan 2027; late filing deadline 16 Feb 2027. — [City Elections page](https://www.portmoody.ca/city-government/elections/)
- The open-data catalogue still lists council-expense datasets for 2022–2026 members (Callan Morrison, Haven Lurbiecki, Kyla Knowles, Samantha Agtarap, Amy Lubik), last modified 2024-09-06. — [DCAT feed](https://data.portmoody.ca/api/feed/dcat-us/1.1.json)
- **CivicInfo BC**: `https://www.civicinfo.bc.ca/election` (redirects to `/elections`) and `/api/` returned HTTP 403 Cloudflare challenges to curl (browser and curl UAs) and WebFetch. BLOCKED — [CivicInfo BC elections](https://www.civicinfo.bc.ca/elections)
- Elections BC's 2026 General Local Elections hub is reachable. — [Elections BC](https://elections.bc.ca/local-elections/2026-general-local-elections/)

### Inferences
- The next general local election would fall in October 2030 (four-year term ending October 2030 per the City); the exact date was not stated on the pages fetched.
- Callan Morrison, Kyla Knowles, Amy Lubik and (as mayor) Haven Lurbiecki appear in both the 2022–2026 expense datasets and the 2026 results, so they are returning members; Chan, Lambert and Thomasen do not appear in those datasets and are presumably new — presumption only, not confirmed by a source.
- Campaign-finance disclosures (due 15 Jan 2027) are a predictable early-2027 story sourced from Elections BC.

### Gaps
- Per-candidate vote counts, the full candidate list, and the two SD43 trustees elected for Port Moody were not retrieved (in PDFs / on sd43 pages not fetched).
- CivicInfo BC's election dataset, formats and terms could not be examined; needs a real browser or a data request to CivicInfo BC.
- Who the previous mayor was and whether they ran again was not verified in this session.
