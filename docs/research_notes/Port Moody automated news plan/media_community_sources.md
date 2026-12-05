# Non-government news, community, events and volunteer sources for Port Moody, BC, and their programmatic access (as of 2026-12-05)

Method note for the report writer. "VERIFIED" means I fetched the URL myself on 2026-12-05 with curl (browser user-agent) or WebFetch and inspected the response (HTTP status, content type, item count, newest `pubDate`). "NOT VERIFIED" means the URL came from a search result or a directory listing and I did not successfully fetch it. "FAILED" means I tried and got an error (status stated). Robots.txt quotations are from the live files fetched the same day. Nothing here is legal advice; terms pages I could not open are listed under Gaps.

## 1. Local news media: who covers Port Moody, current status, feeds, and how to filter for Port Moody

### Takeaway
Port Moody has two live, dedicated local newsrooms, both small non-profits with working full-text WordPress RSS feeds: Tri-Cities Dispatch and Freshet News (the worker co-op founded by laid-off Tri-City News/Burnaby Now/Record journalists). The Tri-City News is closed and its domain now redirects to an archive on Vancouver Is Awesome. Regional outlets cover Port Moody only occasionally (mostly crime and development), and the most practical filter across them is a Google News RSS query, since most per-outlet "Port Moody" tag feeds are stale or missing. The important legal catch: the Dispatch's Terms of Use expressly prohibit aggregating, deep linking, scraping and republishing without prior written consent, and Freshet, Postmedia, CTV and Daily Hive all signal AI/scraping restrictions in robots.txt.

### Cited Findings

#### Tri-City News (CLOSED)
- Every `tricitynews.com` URL I requested (`/rss`, `/robots.txt`, `/local-events`, `/sitemap.xml`) now redirects to an archive page on Vancouver Is Awesome titled "Tri City News Archive", with archive sections for Business, Living, News, Opinion, Sports, etc. VERIFIED. No RSS feed remains; `/rss/port-moody` and `/local-news/port-moody` redirect to VIA 404s. — [Tri City News Archive](https://www.vancouverisawesome.com/tri-city-news-archive)
- The paper was established in 1985 as a weekly, sold by Black Press to Glacier Media in 2015, and its print edition ceased on August 10, 2023. In February 2025 Glacier announced it would close. — [Wikipedia: Tri-City News](https://en.wikipedia.org/wiki/Tri-City_News)
- Closure date conflict: Wikipedia says Glacier announced closure "no later than April 21" — [Wikipedia](https://en.wikipedia.org/wiki/Tri-City_News); the Tri-Cities Chamber's Feb 24, 2025 statement refers to "the planned closure of the TriCity News in May of this year" — [Tri-Cities Chamber](https://www.tricitieschamber.com/2025/02/24/tri-cities-chamber-extends-heartfelt-farewell-to-the-tricity-news/); Canadian Press coverage per search summary gave April 21 for Burnaby Now/Record and May 21 for Tri-City News — [iNFOnews/CP](https://infotel.ca/newsitem/craft-newspaper-closures/cp1232362533); a founder bio at Freshet News says he worked at the Tri-City News "until its closure in April, 2025" — [Freshet News About](https://www.freshetnews.ca/about-us/). Net: announced deadline was May 21, 2025; it appears to have actually stopped in April 2025.
- Glacier Media was renamed Lodestar Media on May 1, 2025. — [Wikipedia: Glacier Media](https://en.wikipedia.org/wiki/Glacier_Media)
- The VIA network footer ("Visit our network of sites") lists Bowen Island Undercurrent, Business in Vancouver, Castanet, Delta Optimist, North Shore News, Pique, REW.ca, Richmond News, Squamish Chief, Times Colonist, Vancouver Is Awesome, Western Investor — no Tri-City News, Burnaby Now or New West Record. VERIFIED. — [Tri City News Archive page footer](https://www.vancouverisawesome.com/tri-city-news-archive)
- An Issuu archive of Tri-City News print/special publications is linked from the archive page. — [Issuu: tri-city-news](https://issuu.com/tri-city-news/stacks/4c11ea32bd8044999111cafe89785f7b)

#### Tri-Cities Dispatch (ALIVE — primary source)
- URL: https://tricitiesdispatch.com/ . Self-described "local media non-profit" covering Coquitlam, Port Coquitlam, Port Moody, Anmore and Belcarra; managing editor Jeremy Shepherd; lists funders above $5,000 as BC General Employees' Union and Indiegraf; says it reaches "over 10,000 residents"; footer "Copyright © 2026 Tri-Cities Dispatch", "Powered by Indiegraf Media". No hard paywall (donation/"Become a Dispatcher" prompts; free newsletter signup). — [Tri-Cities Dispatch About](https://tricitiesdispatch.com/about/)
- Port Moody section is actively updated: "Port Moody on track to hit housing targets" (Dec 2, 2026, Jeremy Shepherd), "Port Moody sidelines small-scale development" (Dec 1, 2026), "Port Moody reapproves next phase of troubled Portwood development" (Nov 29, 2026, Patrick Penner), "Port Moody's free Shoreline Shuttle faces uncertain future after $26-per-ride pilot" (Nov 26, 2026). Roughly 8 Port Moody stories in the 18 days to Dec 2, 2026. VERIFIED via WebFetch. — [Dispatch Port Moody category](https://tricitiesdispatch.com/category/port-moody/)
- RSS: `https://tricitiesdispatch.com/feed/` is valid RSS 2.0, 10 items, newest Dec 4, 2026, with FULL article text in `content:encoded` and per-item category tags (e.g. "Police", "Housing", "City Council"). VERIFIED via WebFetch. — [Dispatch feed](https://tricitiesdispatch.com/feed/)
- Rate limiting: the site returned HTTP 429 "Too Many Requests" to my curl requests for `/feed/`, `/category/port-moody/feed/`, `/wp-json/wp/v2/...` and `/about/` after a small parallel burst, and continued to do so 20+ seconds later. So `/category/port-moody/feed/` (the standard WordPress category feed pattern) is NOT VERIFIED; poll slowly. — [Dispatch category feed (unverified)](https://tricitiesdispatch.com/category/port-moody/feed/)
- `https://tricitiesdispatch.com/tag/port-moody/feed/` exists but is useless: 1 item, dated Aug 13, 2026. VERIFIED. Use the category, not the tag. — [Dispatch tag feed](https://tricitiesdispatch.com/tag/port-moody/feed/)
- Terms of Use (critical): ¶17 "You are permitted to use the website only for your personal, private and non-commercial use."; ¶18 prohibits, without "the prior written consent of the Publisher", to "modify, sell, resell, make derivative works, create a database", "aggregate, deep link, republish", "republish, retransmit, distribute, transfer, communicate or broadcast the website", including "by caching, scraping, harvesting, framing or otherwise". No AI-specific or RSS-specific clause. VERIFIED via WebFetch (quotes as extracted by the fetch tool). — [Dispatch Terms of Use](https://tricitiesdispatch.com/terms-of-use/)
- robots.txt: `User-agent: *` / `Disallow:` (nothing blocked for generic crawlers) but `Disallow: /` for CCBot, ChatGPT-User, GPTBot, Google-Extended, Omgilibot, Omgili, FacebookBot. VERIFIED. — [Dispatch robots.txt](https://tricitiesdispatch.com/robots.txt)
- Patrick Penner is bylined as "Local Journalism Initiative Reporter, Tri-Cities Dispatch" (i.e. federally funded LJI position). — [Dispatch, Apr 17, 2025](https://tricitiesdispatch.com/news-gap-misinformation-port-moody/)

#### Freshet News (ALIVE — launched after the Glacier closures; second primary source)
- URL: https://www.freshetnews.ca/ . "An independent non-profit news co-operative", worker-owned, serving "700,000 readers in New Westminster, Burnaby and the Tri-Cities"; founders Mario Bartel (covered Port Moody council for the Tri-City News 2017–2025), Cornelia Naylor, plus (per bylines) Janis Cleugh and Theresa McManus; funded by donors, advertisers and unions. VERIFIED. — [Freshet News About](https://www.freshetnews.ca/about-us/)
- Homepage on Dec 4, 2026 shows same-day stories including "Suspect in custody after suspicious fires in Port Moody" (Mario Bartel) and a recurring "What's On" events column ("What's On: Dec. 5, 2026", Janis Cleugh). VERIFIED. — [Freshet News](https://www.freshetnews.ca/)
- RSS: `https://www.freshetnews.ca/feed/` valid WordPress RSS, 10 items, newest Sat 05 Dec 2026 05:35 UTC. VERIFIED. — [Freshet feed](https://www.freshetnews.ca/feed/)
- Port Moody filter: there is no Port Moody tag or Tri-Cities category feed (`/tag/port-moody/`, `/category/tri-cities/feed/` return 404; WP REST tag search for "port moody" returns `[]`). The WordPress search feed works: `https://www.freshetnews.ca/?s=%22port+moody%22&feed=rss2` returns 10 items, newest Dec 5, 2026. VERIFIED. — [Freshet search feed](https://www.freshetnews.ca/?s=%22port+moody%22&feed=rss2)
- WP REST API is open: `/wp-json/wp/v2/categories` returns categories incl. News (1,765 posts), Opinion (305), Arts (275), Candidate (217), Election (132), Photo Features (94), Real Estate (64). VERIFIED. — [Freshet WP REST categories](https://www.freshetnews.ca/wp-json/wp/v2/categories?per_page=100&_fields=id,name,slug,count)
- robots.txt uses Cloudflare "Content Signals": `User-agent: *` → `Content-Signal: search=yes,ai-train=no,use=reference`, `Allow: /`; then `Disallow: /` for a long list of AI/training crawlers (Amazonbot, Applebot-Extended, Bytespider, CCBot, ClaudeBot, Diffbot, Google-Extended, GPTBot, anthropic-ai, Claude-Web, cohere-ai, meta-externalagent, etc.). The file defines "search" as "returning hyperlinks and short excerpts" and says it "does not include providing AI-generated search summaries". VERIFIED. — [Freshet robots.txt](https://www.freshetnews.ca/robots.txt)
- Origin: the co-op grew out of the "Save Our Local News" campaign by Bartel, Cleugh, McManus and Naylor, backed by the Union Co-operative Initiative and Unifor; first-phase fundraising passed $25,000 by June 2025. — [The Tyee, June 20, 2025](https://thetyee.ca/Opinion/2025/06/20/These-Reporters-Local-News/)

#### Vancouver Is Awesome (Lodestar; ALIVE; hosts the Tri-City News archive)
- `https://www.vancouverisawesome.com/rss` (20 items, newest Dec 5, 2026) and `https://www.vancouverisawesome.com/rss/local-news` (20 items) are valid. VERIFIED. The generic `/rss` is dominated by wire copy (the same top items appeared in `squamishchief.com/rss`). — [VIA RSS](https://www.vancouverisawesome.com/rss), [VIA local news RSS](https://www.vancouverisawesome.com/rss/local-news)
- The site nav has a "Tri-Cities" item and a "Tri Cities are Awesome" magazine entry, but `/tri-cities` returned HTTP 403 (Cloudflare "Just a moment...") to curl and WebFetch, and guessed feeds `/rss/tri-cities`, `/rss/tri-cities-news`, `/rss/local-news/tri-cities`, `/rss/local-news/port-moody` return 404. NOT VERIFIED whether the Tri-Cities section carries fresh reporting. — [VIA Tri-Cities (403 to bots)](https://www.vancouverisawesome.com/tri-cities)
- robots.txt: `User-agent: * Allow: /`; `Disallow: /` for SemrushBot, GPTBot, PetalBot; `Disallow: /submissions`. VERIFIED. — [VIA robots.txt](https://www.vancouverisawesome.com/robots.txt)

#### Daily Hive Vancouver / Urbanized (ZoomerMedia; ALIVE)
- `https://dailyhive.com/feed/vancouver` valid RSS, 50 items, newest Dec 5, 2026; `https://dailyhive.com/feed/urbanized` valid (newest Dec 2, 2026); `https://dailyhive.com/feed` valid (50 items). VERIFIED. `https://dailyhive.com/tag/port-moody` returns 404 — no tag feed; filter by keyword. — [Daily Hive Vancouver feed](https://dailyhive.com/feed/vancouver), [Urbanized feed](https://dailyhive.com/feed/urbanized)
- robots.txt header (ownership + terms): "ZoomerMedia Limited content is made available for your personal, non-commercial use... Use of any device, tool, or process designed to data mine or scrape the content using automated means is prohibited without prior written permission... Prohibited uses include... (1) text and data mining activities (2) the development of any software, machine learning, artificial intelligence (AI), and/or large language models (LLMs); (3) creating or providing archived or cached data sets containing our content to others; and/or (4) any commercial purposes." It explicitly allows a list of named bots (GPTBot, ClaudeBot, PerplexityBot, Googlebot, etc.) and blocks others (Amazonbot, Bytespider, CCBot, cohere-ai, Diffbot, FacebookBot...). VERIFIED. — [Daily Hive robots.txt](https://dailyhive.com/robots.txt)

#### Postmedia: Vancouver Sun / The Province (ALIVE; metered paywall not tested)
- `https://vancouversun.com/feed` redirects to the HTML homepage (no feed); `/tag/port-moody/feed` redirects to the HTML tag page `https://vancouversun.com/tag/port-moody/` (exists, HTML only). VERIFIED. — [Vancouver Sun Port Moody tag](https://vancouversun.com/tag/port-moody/)
- `https://theprovince.com/feed` is a valid RSS feed (10 items, newest Dec 5, 2026). `https://theprovince.com/tag/port-moody/feed` redirects to `feed.xml` and returns 49 items but the newest is Feb 18, 2023 — stale. VERIFIED. — [The Province feed](https://theprovince.com/feed)
- robots.txt blocks, under "AI / LLM Crawlers", `Disallow: /` for Applebot-Extended, Bytespider, CCBot, ChatGPT-User, Claude-Web, ClaudeBot, Cohere, GPTBot, Google-Extended, Meta-ExternalAgent, OAI-SearchBot, Perplexity-User, PerplexityBot, anthropic-ai and others, plus `User-Agent: __usage_ai-training Disallow: /`; generic bots are barred from `/?s=` and `/search`. VERIFIED. — [Vancouver Sun robots.txt](https://vancouversun.com/robots.txt)

#### CBC British Columbia (public broadcaster; ALIVE; no paywall)
- `https://www.cbc.ca/webfeed/rss/rss-canada-britishcolumbia` valid RSS, 20 items, newest Dec 5, 2026. VERIFIED. No Port Moody-specific feed; filter by keyword. — [CBC BC RSS](https://www.cbc.ca/webfeed/rss/rss-canada-britishcolumbia)
- An undocumented JSON endpoint `https://www.cbc.ca/aggregate_api/v1/items?q=port+moody` returned 10 JSON items (fields `id,title,description,source,publishedAt,...`), but results were old (2015–2021 Port Moody stories), i.e. relevance- not recency-sorted. VERIFIED it responds; unsupported/undocumented. — [CBC aggregate API](https://www.cbc.ca/aggregate_api/v1/items?q=port+moody)
- robots.txt disallows `/search/` and assorted paths for all agents. VERIFIED. — [CBC robots.txt](https://www.cbc.ca/robots.txt)

#### Global BC (Corus; ALIVE; no paywall)
- `https://globalnews.ca/bc/feed/` valid RSS (10 items, newest Dec 5, 2026). `https://globalnews.ca/tag/port-moody/feed/` is valid but stale (newest item Sep 6, 2025). `https://globalnews.ca/?s=port+moody&feed=rss2` valid (newest Jul 8, 2026; items like "Port Moody RIBFEST", "Port Moody development in court"). VERIFIED. — [Global BC feed](https://globalnews.ca/bc/feed/), [Global Port Moody tag feed](https://globalnews.ca/tag/port-moody/feed/)
- robots.txt disallows `/wp-json/` for all; no AI-bot rules. VERIFIED. — [Global robots.txt](https://globalnews.ca/robots.txt)

#### CTV Vancouver (Bell Media; ALIVE)
- Old feed `bc.ctvnews.ca/rss/ctv-vancouver-news-1.822352` now 404s. Working Arc feed: `https://www.ctvnews.ca/arc/outboundfeeds/rss/category/vancouver/?outputType=xml` (55 items, newest Dec 5, 2026). VERIFIED. — [CTV Vancouver Arc RSS](https://www.ctvnews.ca/arc/outboundfeeds/rss/category/vancouver/?outputType=xml)
- robots.txt: `Disallow: /rss/` for all agents and `Disallow: /` for GPTBot, ChatGPT-User, OAI-SearchBot, PerplexityBot, CCBot and an Anthropic agent (file truncated in my capture). VERIFIED. — [CTV robots.txt](https://www.ctvnews.ca/robots.txt)

#### CityNews Vancouver (Rogers; ALIVE)
- `https://vancouver.citynews.ca/feed/` valid (10 items, newest Dec 5, 2026). `/tag/port-moody/feed/` returns 404. Search feed `https://vancouver.citynews.ca/?s=port+moody&feed=rss2` valid and fresh (newest "Alleged arsonist arrested in Port Moody", Dec 4, 2026). VERIFIED. — [CityNews feed](https://vancouver.citynews.ca/feed/), [CityNews Port Moody search feed](https://vancouver.citynews.ca/?s=port+moody&feed=rss2)
- robots.txt: `User-agent: *` `Crawl-delay: 10`; events-calendar action paths disallowed. VERIFIED. — [CityNews robots.txt](https://vancouver.citynews.ca/robots.txt)

#### The Tyee (independent non-profit; ALIVE; no paywall)
- `https://thetyee.ca/rss2.xml` valid (21 items, newest Dec 4, 2026). robots.txt: `Allow: /` except `/cms/` and print pages. VERIFIED. — [Tyee RSS](https://thetyee.ca/rss2.xml), [Tyee robots.txt](https://thetyee.ca/robots.txt)

#### Business in Vancouver (Lodestar; ALIVE)
- `https://www.biv.com/rss` valid (20 items, newest Dec 5, 2026). robots.txt is just `User-agent: * Allow: /`. VERIFIED. — [BIV RSS](https://www.biv.com/rss), [BIV robots.txt](https://www.biv.com/robots.txt)

#### Storeys (real estate news; ALIVE)
- `https://storeys.com/feed/` redirects to `https://storeys.com/feeds/feed.rss`, valid (30 items, newest Dec 3, 2026; national, includes BC deals). robots.txt blocks only `/core/*`, `/r/*`, `/mnt/*`. VERIFIED. — [Storeys feed](https://storeys.com/feeds/feed.rss), [Storeys robots.txt](https://storeys.com/robots.txt)

#### Black Press outlets (now on Carpenter Media Group infrastructure)
- Black Press has no Tri-Cities title (it sold the Tri-City News to Glacier in 2015). — [Wikipedia: Tri-City News](https://en.wikipedia.org/wiki/Tri-City_News)
- Nearest title: Maple Ridge News, `https://mapleridgenews.com/feed/` valid (10 items, newest Dec 5, 2026); its robots.txt references `canada-two.carpentermediagroup.com` sitemaps and blocks nothing. VERIFIED. — [Maple Ridge News feed](https://mapleridgenews.com/feed/), [robots.txt](https://www.mapleridgenews.com/robots.txt)

#### Burnaby Now / New West Record (CLOSED)
- `burnabynow.com/rss` and `newwestrecord.ca/rss` redirect to `vancouverisawesome.com/burnaby-now-archive` and `/new-west-record-archive`. VERIFIED (redirect target; page itself returned 403 to curl). — [Burnaby Now archive](https://www.vancouverisawesome.com/burnaby-now-archive)

#### Cross-outlet filters (aggregator feeds)
- Google News RSS search works: `https://news.google.com/rss/search?q=%22Port+Moody%22&hl=en-CA&gl=CA&ceid=CA:en` returned 101 items (newest Dec 4, 2026). VERIFIED. Adding `when:7d` works. In the 7-day window the sources were: FloHockey (10, hockey-player noise), Tri-Cities Dispatch (4), Vancouver Sun (3), Vancouver Is Awesome (2), Freshet News (2), CTV News (1), CityNews Vancouver (1), plus unrelated outlets (Port Alberni Valley News, Mission City Record, CHL). — [Google News RSS query](https://news.google.com/rss/search?q=%22Port+Moody%22&hl=en-CA&gl=CA&ceid=CA:en)
- Bing News RSS works: `https://www.bing.com/news/search?q=%22Port+Moody%22&format=rss` returned 7 items (newest Dec 4, 2026). VERIFIED. — [Bing News RSS](https://www.bing.com/news/search?q=%22Port+Moody%22&format=rss)

### Inferences
- In the week sampled, genuinely local Port Moody journalism came from exactly two outlets (Dispatch ~4 stories, Freshet ~2); regional outlets appeared only for a crime story (arson arrest). An aggregator will be thin without those two, and both are small non-profits whose survival is donation-dependent.
- Because the Dispatch's terms prohibit "aggregate, deep link" without written consent, and Freshet's robots signals allow search-style links/short excerpts but say no to AI-generated summaries and AI training, the lawful path for the two core sources is to ask each for written permission (both are tiny and reachable) and, absent that, limit use to headline + link + attribution with no AI rewriting of their text.
- Full-text `content:encoded` in the Dispatch feed makes over-copying technically easy; the aggregator should deliberately store only title/link/date/short excerpt.
- Per-outlet "Port Moody" tag feeds are unreliable (Global stale since Sep 2025, Province since 2023, CityNews/Daily Hive 404). WordPress search feeds (`?s=port+moody&feed=rss2`) on Freshet, CityNews and Global, plus Google News RSS with a noise filter (drop sports-player mentions), are the workable filters. Note Postmedia's robots.txt disallows `/?s=` and `/search`.
- The generic Lodestar `/rss` endpoints are network wire feeds; use `/rss/local-news` and keyword-filter.

### Gaps
- I could not open VIA/Lodestar's terms of service (`/other/terms-of-service`, 403 Cloudflare), Postmedia's terms (guessed URL 404), Bell Media's terms (404), CBC's reuse/permissions page (page body empty to curl), or the full ZoomerMedia legal page text. Their exact linking/excerpting clauses are unconfirmed.
- Whether VIA's "Tri-Cities" section publishes original Tri-Cities reporting in late 2026, and whether it has an RSS endpoint, is unverified (403).
- Dispatch newsletter platform/frequency and legal form (society vs. other non-profit) not confirmed from the site; a search-result snippet (Muck Rack) describes a daily morning newsletter. — [Muck Rack listing](https://muckrack.com/media-outlet/tricitiesdispatch)
- Freshet News launch date, print edition status, and newsletter platform not confirmed. Its terms/privacy are only an anchor on the About page (`/about-us#privacy`) that I did not read in full.
- Paywall status of Vancouver Sun/Province was not tested; Dispatch and Freshet show donation prompts, no hard paywall observed.
- "The Port Moody Report" or any similarly named outlet: I found no evidence it exists. No Port Moody-specific Substack/Ghost news newsletter surfaced in searches.

## 2. State of local news coverage: is there a documented news gap?

### Takeaway
Yes. The Tri-Cities lost its 40-year-old paper of record in spring 2025 (print had already ended in August 2023), the City of Port Moody formally budgeted to fill the resulting "gap in information", and national data show the pattern is systemic: 640 local outlets closed in 407 Canadian communities since 2008, with BC second only to Ontario and Quebec. Meta's news block (since August 2023) cut Canadian outlets' Facebook/Instagram engagement by about 85% and left roughly 30% of previously active local outlets inactive on social media.

### Cited Findings
- Local News Map, October 1, 2026 report: "Between 2008 and October 1, 2026, 640 local news outlets closed in 407 communities across Canada"; 466 (73%) were community newspapers; 453 outlets launched in the period, of which 167 subsequently closed and 286 (in 194 communities) remain. — [Local News Map Data, Oct 1, 2026 (PDF)](https://s35582.pcdn.co/wp-content/uploads/2026/10/LocalNewsMapDataOctober2026.pdf)
- Same report, British Columbia since 2008: 95 closings (incl. mergers), 44 new outlets, 30 service reductions, 11 service increases, 180 markers total (95 newspaper, 47 online/digital, 26 radio, 12 TV). Glacier Media appears in the ownership tables with 47 and 38 markers. — [Local News Map Data, Oct 1, 2026 (PDF)](https://s35582.pcdn.co/wp-content/uploads/2026/10/LocalNewsMapDataOctober2026.pdf)
- The map is a joint project of Toronto Metropolitan University's Local News Research Project (April Lindgren) and UBC's SpICE Lab (Jon Corbett); reports and raw-data spreadsheets are published every two months and archived. Raw data: `https://s35582.pcdn.co/wp-content/uploads/2026/10/October-1-2026-raw-data.xlsx`. — [LNRP data reports index](https://localnewsresearchproject.ca/2026/10/06/local-news-map-data-reports/)
- Port Moody council voted 6-1 on April 15, 2025 to endorse a five-point communications strategy explicitly to fill the news gap: proactive messaging, rapid response to misinformation, a centralized fact-checked news hub on the city website, visual storytelling, regular council-decision updates; funded with $50,000 for the rest of 2025 and $85,000 added to the 2026 base budget. Communications manager Lindsay Todd: "I think we can reasonably anticipate a gap in information being pushed out to the community". Coun. Haven Lurbiecki voted against, questioning who defines misinformation. — [Tri-Cities Dispatch, Apr 17, 2025](https://tricitiesdispatch.com/news-gap-misinformation-port-moody/)
- The Tri-Cities Chamber called the Tri-City News "an essential part of our community" since 1985. — [Tri-Cities Chamber, Feb 24, 2025](https://www.tricitieschamber.com/2025/02/24/tri-cities-chamber-extends-heartfelt-farewell-to-the-tricity-news/)
- The founding journalists of what became Freshet News wrote that the Glacier closures left roughly 600,000 residents (Burnaby, New Westminster, Tri-Cities) in a local news desert, and cited a Canadian Centre for Policy Alternatives report finding 2.5 million Canadians with almost no local news source, with suburbs worst affected. — [The Tyee, June 20, 2025](https://thetyee.ca/Opinion/2025/06/20/These-Reporters-Local-News/)
- Meta news block: the Media Ecosystem Observatory's one-year report found Canadian outlets lost about 85% of their Facebook/Instagram engagement (a 43% total engagement decline), and about 30% of local outlets previously active on social media (212 outlets) became inactive (figures as reported in search summaries of CBC coverage; I did not open the primary report). — [CBC: One year after news ban](https://amp.cbc.ca/lite/story/1.7281101)
- The City of Port Moody stopped posting to X except for emergencies effective January 14, 2026, directing residents to Facebook, its website and email subscriptions (search-result summary of the city notice). — [City of Port Moody notice](https://www.portmoody.ca/news/posts/city-of-port-moody-will-no-longer-use-social-media-platform-x)
- In the April 2025 council debate a councillor cited a Facebook question that drew "72 responses, most of them wrong" as an example of local misinformation. — [Tri-Cities Dispatch, Apr 17, 2025](https://tricitiesdispatch.com/news-gap-misinformation-port-moody/)

### Inferences
- The gap is partially refilled in late 2026 by two reporter-driven non-profits, but capacity is far below a legacy newsroom: the Dispatch names one managing editor plus an LJI-funded reporter; Freshet has four founders spread over five municipalities.
- Because Meta blocks news links in Canada, local outlets cannot distribute on Facebook/Instagram, which is where Port Moody residents' community groups live. An independent aggregation site that links out to the outlets fills a real distribution hole, and is a reason the outlets might grant permission.
- The city's own "news hub" is now a major originator of Port Moody information, which is a government source (out of scope here) but will overlap heavily with what the two newsrooms report.

### Gaps
- I did not locate the specific Local News Map markers for Tri-City News/Port Coquitlam (the raw XLSX would show them); not opened.
- MEO figures are second-hand via search summary; primary report not fetched. A "58% vs 24%" local-vs-national engagement loss figure surfaced in a search summary but could not be verified and is excluded.
- No audience or staffing numbers for Dispatch/Freshet beyond their own claims ("over 10,000 residents"; "700,000 readers" served area).

## 3. Community organizations: sites, feeds, status

### Takeaway
The City's "Community groups and clubs" page is the best machine-harvestable master list (about 60 organizations with URLs). Only a minority expose usable feeds: Mossom Creek, Tri-Cities Chamber, Tri-Cities Pride, Port Moody Film Society, Burke Mountain Naturalists and Soroptimist TriCities have live WordPress RSS; most others (Port Moody Ecological Society, PoMoArts, POMO Museum, SHARE, Golden Spike Days, neighbourhood associations) are HTML-only, bot-protected, Google Sites or Facebook-only.

### Cited Findings
- Master directory: the City's page lists neighbourhood associations, service clubs, arts, sports, environmental and youth groups with outbound links (extracted below). VERIFIED. — [City of Port Moody: Community groups and clubs](https://www.portmoody.ca/parks-recreation-and-environment/discover-port-moody/community-groups-and-clubs/)

Feeds that work (all VERIFIED 2026-12-05):
- Burrard Inlet Marine Enhancement Society / Mossom Creek Hatchery: `https://mossomcreek.org/feed/` — 10 items, newest Sep 29, 2026 ("Remembering Ruth Foster", "50th Anniversary Celebration"); WP REST API open (`/wp-json/wp/v2/posts`); robots.txt `Crawl-delay: 10`, blocks only `/wp-content/uploads/wpforms/`. Low frequency (a few posts a year). — [Mossom Creek feed](https://mossomcreek.org/feed/), [robots.txt](https://mossomcreek.org/robots.txt)
- Tri-Cities Chamber of Commerce: `https://www.tricitieschamber.com/feed/` — 10 items, newest Nov 30, 2026 ("Tri-Cities Chamber Welcomes 2027 Board of Directors at 55th Annual General Meeting"); robots.txt blocks nothing. Events live on a separate member system `business.tricitieschamber.com/events/calendar`, which returned 403 (Cloudflare challenge) to curl; `/events/feed/` 404. — [Chamber feed](https://www.tricitieschamber.com/feed/), [Chamber robots.txt](https://www.tricitieschamber.com/robots.txt)
- Tri-Cities Pride Society: `https://tricitiespride.ca/feed/` — 10 items, newest Nov 10, 2026. — [Tri-Cities Pride feed](https://tricitiespride.ca/feed/)
- Port Moody Film Society: `https://pmfilm.ca/feed/` — 9 items, newest Sep 14, 2026. — [PM Film Society feed](https://pmfilm.ca/feed/)
- Burke Mountain Naturalists: `https://www.burkemountainnaturalists.ca/feed/` — 5 items, newest Oct 9, 2026. — [BMN feed](https://www.burkemountainnaturalists.ca/feed/)
- Soroptimist International of TriCities: `https://soroptimisttricities.org/feed/` — valid RSS (34 KB; newest date not captured). — [Soroptimist feed](https://soroptimisttricities.org/feed/)
- PoCo Heritage: `https://pocoheritage.org/feed/` valid RSS (Port Coquitlam, adjacent). — [PoCo Heritage feed](https://pocoheritage.org/feed/)
- Lower Mainland Green Team (runs invasive-pull events in Port Moody parks; listed by the City): Meetup group RSS `https://www.meetup.com/the-lower-mainland-green-team/events/rss/` (3 items) and iCal `.../events/ical/` (text/calendar) both respond. Caveat: Meetup's robots.txt disallows `*/events/rss/*` and `*/calendar/*` feed paths. — [Green Team Meetup RSS](https://www.meetup.com/the-lower-mainland-green-team/events/rss/), [Meetup robots.txt](https://www.meetup.com/robots.txt)

Feeds that exist but are stale or empty (VERIFIED):
- Rotary Club of Port Moody (organizer of RibFest): `https://portmoodyrotary.ca/feed/` — 2 items, newest May 9, 2021 ("Hello world!"); site alive ("The people who bring you RibFest"); City links instead to ClubRunner `https://portal.clubrunner.ca/257/`. — [Rotary feed](https://portmoodyrotary.ca/feed/)
- Port Moody Foundation: `https://portmoodyfoundation.ca/feed/` valid but 0 items; site alive. — [PM Foundation](https://portmoodyfoundation.ca/)
- Rocky Point Sailing Association: `https://rpsa.ca/feed` newest May 25, 2025. — [RPSA feed](https://rpsa.ca/feed)
- Theatrix Youtheatre: feed newest 2019. Summer Sundays concert series (`summersundays.ca/feed/`), Twin Sails Brewing (`twinsailsbrewing.com/feed/`), Port Moody Men's Shed (`bcmensshed.ca/portmoody/feed/`), Place des Arts and Evergreen Cultural Centre (redirects to `evergreenarts.ca`) all return valid but empty (0-item) feeds. — [Summer Sundays feed](https://summersundays.ca/feed/)

No feed / HTML only / blocked (VERIFIED unless noted):
- Port Moody Ecological Society (Noons Creek Hatchery): `https://www.noonscreek.org/` alive (Squarespace); `/feed/`, `/news?format=rss`, `/blog?format=rss` 404. HTML only. — [PMES](https://www.noonscreek.org/)
- PoMoArts: `https://www.pomoarts.ca/` (Webflow; "Last Published: Wed Dec 02 2026"); `/feed` 404; events at `/exhibitions-events/events` HTML only; `sitemap.xml` available; robots.txt contains only the sitemap line. — [PoMoArts events](https://www.pomoarts.ca/exhibitions-events/events), [robots.txt](https://www.pomoarts.ca/robots.txt)
- Port Moody Heritage Society: the City now links "POMO Museum" at `https://www.pomo.museum/` (alive, no `/feed/`); the old `portmoodymuseum.org` returns HTTP 500 (WordPress fatal error) on every URL. — [POMO Museum](https://www.pomo.museum/)
- Golden Spike Days: `https://www.goldenspike.ca/` returns 403 "Checking Your Request" bot challenge. — [Golden Spike Days](https://www.goldenspike.ca/)
- SHARE Family & Community Services: `https://sharesociety.ca/` alive; `/feed` and `/events` 404; robots.txt blocks nothing. — [SHARE](https://sharesociety.ca/), [robots.txt](https://sharesociety.ca/robots.txt)
- Eagle Ridge Hospital Foundation: `https://erhf.ca/` alive; `/feed/` returns 403. — [ERHF](https://erhf.ca/)
- Glenayre Community Association: Google Sites at `http://www.myglenayre.ca/home`; news page actively maintained (entries "POSTED: DEC 1.26 UPDATED: DEC 3.26", links a "Port Moody Events Newsletter DEC 2026 - JAN 2027"). HTML only. — [Glenayre CA news](https://sites.google.com/a/myglenayre.ca/web/news)
- College Park Community Association: Google Sites `https://sites.google.com/site/webcollegepark/`; content reported as dated 2017–2020 (search summary; NOT VERIFIED by fetch). — [College Park CA](https://sites.google.com/site/webcollegepark/)
- Klahanie Community Association: `http://klahaniecommunity.com/` (its `/feed/` is an HTML "Instagram Feed" page, not RSS). — [Klahanie](https://klahaniecommunity.com/feed/)
- Pleasantside Community Association and TROPICA (The Residents of Pleasantside IOCO Communities Association): Facebook pages only. — [City groups page](https://www.portmoody.ca/parks-recreation-and-environment/discover-port-moody/community-groups-and-clubs/)
- Youth sports: Port Moody Soccer Club `https://portmoodysoccer.com/` (alive; `/feed/` returned 429), Port Moody Amateur Hockey Association `https://pmaha.com/` (alive), Port Moody Lacrosse `https://portmoodylacrosse.org/` (`/feed/` 500), plus Coquitlam/Port Moody Minor Baseball, Coquitlam-Moody Ringette, Port Moody Aquarians, Inlet Skating Club etc. per the City list (not individually fetched). — [City groups page](https://www.portmoody.ca/parks-recreation-and-environment/discover-port-moody/community-groups-and-clubs/)
- Other arts/culture listed by the City (not all fetched): ArtsConnect `https://artsconnect.ing/` (403 Cloudflare), Port Moody Art Association (no feed), Inlet Theatre Music Series `https://www.portmoodymusic.com/series-concerts` (403 bot check), Yarilo Music, Tri-City Potters, Blackberry Artists' Society, Pacific Digital Photography Club. `inlettheatre.ca` redirects to the City's Inlet Theatre and Galleria page. — [City groups page](https://www.portmoody.ca/parks-recreation-and-environment/discover-port-moody/community-groups-and-clubs/)
- Royal Canadian Legion Branch 119 (Port Moody): website reported as `legion119.ca` (from a City news post via search; NOT VERIFIED by fetch). — [City of Port Moody Legion post](https://www.portmoody.ca/news-and-notices/posts/city-council-presents-port-moody-legion-with-commemorative-plaque-in-recognition-of-royal-canadian-legion-s-100th-anniversary/)
- Moody Centre Station TOD Area Master Planning Group (a developer consortium, not a residents' group): `https://moodycentretod.ca/` alive. — [Moody Centre TOD](https://moodycentretod.ca/)

Social platforms:
- Reddit: `https://www.reddit.com/r/PortMoody/.rss` returned 404 with an Atom error body; r/tricities, r/TriCitiesBC and r/coquitlam `.rss` returned 429, and JSON/old.reddit returned 403 (login redirect). Reddit's robots.txt is `User-agent: * Disallow: /` and points to its Public Content Policy. VERIFIED. Search results show r/Coquitlam is the active subreddit carrying Tri-Cities/Port Moody posts. — [Reddit robots.txt](https://www.reddit.com/robots.txt)
- Facebook: robots.txt opens with "Collection of data on Facebook through automated means is prohibited unless you have express written permission from Facebook" and disallows AI-training agents and ClaudeBot etc. VERIFIED. — [Facebook robots.txt](https://www.facebook.com/robots.txt)

### Inferences
- A realistic community-org ingest is: 6–8 RSS feeds (low volume, a handful of posts a month combined) plus polite HTML change-detection on roughly a dozen key pages (PMES, PoMoArts, POMO Museum, SHARE, Glenayre CA, Rotary/RibFest, Golden Spike), and manual/email-newsletter intake for Facebook-only groups (Pleasantside, TROPICA, curling, rowing).
- Sites behind bot challenges (Golden Spike, Volunteer BC, portmoodymusic.com, ArtsConnect, chamber events) are signalling they do not want automated access; treat as contact-for-permission or email-subscription sources rather than working around the challenge.
- Community groups generally want publicity; a simple "submit your event/news" form and a permission email would cover most of them more reliably than scraping.

### Gaps
- Not found / not verified: a Port Moody Kinsmen club (search returned only Port Coquitlam Kinsmen), a Brewers Row or Shoreline business association (`brewersrow.ca` is a parked "lander" redirect; several guessed domains do not resolve), a Moody Centre or Heritage Mountain residents' association website, Friends-of groups, churches, and the food bank (SHARE runs the Tri-Cities food bank per its service scope, but I did not verify a food-bank page; guessed `tricitiesfoodbank.*` domains do not resolve).
- Facebook group names, sizes and activity (e.g. Port Moody community groups, Buy Nothing) could not be checked; Facebook is not fetchable and scraping is prohibited.
- r/Coquitlam activity level and whether r/PortMoody exists under another capitalization could not be confirmed because Reddit blocks unauthenticated access; Reddit access would need its official API under its terms.
- Posting frequency for most HTML-only organizations not measured.

## 4. Volunteer opportunity sources

### Takeaway
There is no feed or open API for Tri-Cities volunteer postings. The regional volunteer centre is Community Volunteer Connections at volunteerconnections.ca (note: the look-alike `.net` domain has been hijacked by Thai-language spam), GoVolunteer.ca has been folded into Vantage Point and now points to Volunteer Connector, and the City, SHARE and Eagle Ridge Hospital all run intake through Better Impact application forms rather than public listings. Volunteer aggregation will be HTML scraping of a few directories plus hand-curated standing links.

### Cited Findings
- Community Volunteer Connections (CVC): `https://volunteerconnections.ca/` alive (WordPress). 211 BC describes it as the "Volunteer resource centre [that] promotes volunteerism in the Tri-Cities area (Coquitlam, Port Coquitlam, and Port Moody as well as Anmore and Belcarra)" with "a volunteer opportunity posting board... available online". VERIFIED. — [CVC](https://volunteerconnections.ca/), [211 BC listing](https://bc.211.ca/agency-details/community-volunteer-connections-cvc-9487764/)
- CVC's "Find Volunteer Opportunities" page links to a "Volunteer Opportunity Directory" where "Nonprofit organizations manage their own volunteer recruitment and applications", plus a downloadable Youth Volunteer Directory; also runs a Volunteer Fair and volunteer information sessions. VERIFIED. — [CVC Find Volunteer Opportunities](https://volunteerconnections.ca/find-volunteer-opportunities/)
- CVC blog RSS `https://volunteerconnections.ca/feed/` is valid but low-value for listings: 8 items, newest Mar 26, 2025 ("Volunteering in The Tri-Cities Post-Pandemic"). robots.txt blocks nothing material. VERIFIED. — [CVC feed](https://volunteerconnections.ca/feed/)
- WARNING: `volunteerconnections.net` (an old/alternate CVC domain) now serves Thai-language spam articles in its feed (newest Dec 2, 2026). VERIFIED. Do not ingest. — [volunteerconnections.net feed](https://volunteerconnections.net/feed/)
- The City lists CVC as its referral for volunteer opportunities and the City's own page says: "Volunteer applications for community events will reopen in May 2027", "We are not accepting new Recreation Volunteer applications at this time", and the Citizen Advisory Group (250+ residents) is "not accepting applications... at this time". Events needing volunteers: Canada Day, Car Free Day, Cheer at the Pier, CPKC Holiday Train; minimum age 14. VERIFIED. (`/en/city-hall/volunteering.aspx` redirects here.) — [City of Port Moody: Volunteering](https://www.portmoody.ca/parks-recreation-and-environment/volunteering/)
- GoVolunteer.ca: `https://www.govolunteer.ca/` redirects to `https://thevantagepoint.ca/govolunteer/`, which says "Find volunteer opportunities and engage dedicated volunteers through Volunteer Connector". So GoVolunteer as a standalone listing site is retired/merged. Vantage Point robots.txt blocks nothing. VERIFIED. — [Vantage Point GoVolunteer page](https://thevantagepoint.ca/govolunteer/)
- Volunteer Connector: `https://www.volunteerconnector.org/` alive ("Browse Volunteer Opportunities"); robots.txt disallows only `/admin/`, `/login?next=*`, `/auth/`, `/organizations/auth/`, `/page-*/`. No feed/API link found on the homepage; my guessed search URL (`/search?location=...`) returned 404. VERIFIED (site and robots). — [Volunteer Connector](https://www.volunteerconnector.org/), [robots.txt](https://www.volunteerconnector.org/robots.txt)
- Fraser Health / Eagle Ridge Hospital: page "Volunteer opportunities - Tri-Cities (Port Moody, Coquitlam, Port Coquitlam)" is alive (minimum age 16, Tri-Cities residency per search summary); the Better Impact public page for Eagle Ridge Hospital shows only "Apply to Volunteer" / login (no public opportunity list). VERIFIED. — [Fraser Health ERH volunteering](https://www.fraserhealth.ca/about-us/volunteer-opportunities/volunteer-opportunities-eagle-ridge-hospital-and-manor), [Better Impact: Eagle Ridge Hospital](https://app.betterimpact.com/PublicOrganization/b8eea4ba-c71f-4508-b810-948fd29b7a62/1)
- Better Impact robots.txt disallows `/Application/`, `/Status`, `/Content/`, `/Images/`, `/System/` (so application forms are off-limits to crawlers; `PublicOrganization` pages are not disallowed). VERIFIED. — [Better Impact robots.txt](https://app.betterimpact.com/robots.txt)
- SHARE: `https://sharesociety.ca/volunteer-for-share` is a static page linking to two Better Impact application forms (`app.betterimpact.com/Application?OrganizationGuid=d30b7a24-...`) and a PDF flyer for English Practice Groups volunteers. VERIFIED. — [SHARE volunteering](https://sharesociety.ca/volunteer-for-share)
- CharityVillage: robots.txt `Crawl-delay: 10`, `Allow: /`, `Disallow: /api/gmapi`; site is a JS app (my location query redirected to `/jobs`). VERIFIED robots only. — [CharityVillage robots.txt](https://www.charityvillage.com/robots.txt)
- Volunteer BC: `https://www.volunteerbc.bc.ca/` returns 403 "Checking Your Request" to automated clients. Volunteer Canada `https://volunteer.ca/` alive (national advocacy body; no local listings checked). VERIFIED. — [Volunteer BC](https://www.volunteerbc.bc.ca/), [Volunteer Canada](https://volunteer.ca/)
- School District 43 publishes a "Youth Volunteer Directory 2026" PDF covering Port Moody, Coquitlam and Port Coquitlam (search result; NOT fetched). — [SD43 Youth Volunteer Directory 2026](https://www.sd43.bc.ca/school/heritagewoods/ProgramsServices/career/Documents/youth-volunteer-directory-2026.pdf)
- Hatcheries/stewardship: Mossom Creek (feed above) and PMES/Noons Creek (HTML) recruit volunteers through their own sites; Lower Mainland Green Team publishes volunteer events via Meetup RSS/iCal (see section 3). — [Mossom Creek](https://mossomcreek.org/feed/), [PMES](https://www.noonscreek.org/)

### Inferences
- Most Port Moody volunteering is "standing" recruitment (apply any time) rather than dated postings, so a curated, periodically re-verified directory page (organization, role type, apply link, last-checked date) fits the data better than a feed-driven listing.
- Dated volunteer calls can be derived from event feeds (Green Team Meetup iCal, hatchery open houses, City event-volunteer windows such as the May 2027 reopening) and from keyword-matching news items ("volunteers needed").
- The CVC directory is the single highest-value target; because it is a small charity, asking for a data-sharing arrangement (or simply linking to it) is safer than scraping.

### Gaps
- I did not capture the actual URL/platform of CVC's "Volunteer Opportunity Directory" (the link target was not in the extracted HTML), so whether it is Volunteer Connector, Better Impact or a custom board, and whether it can be filtered to Port Moody, is unconfirmed.
- Volunteer Connector's URL scheme for location search, and whether it offers an API/embed for partners, not determined.
- Port Moody Public Library volunteer page, festival volunteer pages (RibFest, Golden Spike Days) not fetched.
- CharityVillage and Volunteer BC terms of use not read.

## 5. Events sources

### Takeaway
No Port Moody events source offers a clean public API. The City calendar and library expose HTML (the City calendar has a parseable list endpoint), PoMoArts is HTML only, Eventbrite removed public event search from its API in 2019 and disallows its RSS/directory paths in robots.txt, Meetup's API now requires a paid Pro subscription (though per-group RSS/iCal still respond), and Facebook events are off-limits to automation. Freshet News' weekly "What's On" column is the nearest thing to a curated local events feed.

### Cited Findings
- City events calendar (government, noted for completeness): `calendar.portmoody.ca` redirects to `https://ecalendar.portmoody.ca/`; the list endpoint `https://ecalendar.portmoody.ca/default/_List?limit=5` returns an HTML fragment ("13 Results Found", Dec 5–31, 2026); a guessed `/default/Feed` returns 404. VERIFIED. — [City eCalendar](https://ecalendar.portmoody.ca/default/Month)
- Port Moody Public Library: site is `https://portmoodylibrary.ca/` (the guessed `library.portmoody.ca` does not resolve); `/events` lists "Displaying 1 - 10 of 145" event instances in HTML with date filters; `/rss.xml` exists but has 0 items; `?_format=json` returns 406; `/robots.txt` returns 404 (no robots file); catalogue is on BiblioCommons. VERIFIED. — [PMPL events](https://portmoodylibrary.ca/events)
- PoMoArts events: HTML only at `/exhibitions-events/events` (Webflow), sitemap available. VERIFIED. — [PoMoArts events](https://www.pomoarts.ca/exhibitions-events/events)
- Inlet Theatre: `inlettheatre.ca` redirects to the City's "Inlet Theatre and Galleria" page. VERIFIED. — [Inlet Theatre and Galleria](https://www.portmoody.ca/arts-culture-and-heritage/inlet-theatre-and-galleria/)
- Eventbrite: the Event Search API was shut down in December 2019, and `/v3/events/search/` no longer returns public events; only by-ID/organizer/venue retrieval remains (search summary of Eventbrite's changelog and developer group). — [Eventbrite API changelog](https://www.eventbrite.co/platform/docs/changelog), [Eventbrite API group notice](https://groups.google.com/g/eventbrite-api/c/FT2MsDswdrA)
- Eventbrite's public discovery page `https://www.eventbrite.ca/d/canada--port-moody/events/` returns HTTP 200 HTML (632 KB). robots.txt disallows `/rss/`, `/atom/`, `/events/rss/`, `/directory/`, `*?calendar*` and assorted API paths; `/d/` is not listed among the disallows I captured (file truncated). VERIFIED. — [Eventbrite Port Moody listing](https://www.eventbrite.ca/d/canada--port-moody/events/), [Eventbrite robots.txt](https://www.eventbrite.com/robots.txt)
- Meetup: API access changed in February 2025; the GraphQL API "is a feature available exclusively to customers with an active Meetup Pro subscription", and Pro does not guarantee OAuth approval (search summary of Meetup help centre). — [Meetup help: API access](https://help.meetup.com/hc/en-us/articles/41467209211917-What-happens-to-my-API-access-when-my-Meetup-Pro-subscription-expires)
- Meetup per-group feeds still respond (Lower Mainland Green Team RSS and iCal, VERIFIED) but robots.txt disallows `*/events/rss/*`, `*/events/atom/*`, `*/calendar/*rss*` for all agents. — [Meetup robots.txt](https://www.meetup.com/robots.txt)
- Facebook events/groups: automated collection prohibited without written permission (robots.txt notice); a group URL returned HTTP 400 to curl. VERIFIED. — [Facebook robots.txt](https://www.facebook.com/robots.txt)
- Tri-City News events calendar: gone (`tricitynews.com/local-events` redirects to the VIA archive). VERIFIED. — [Tri City News Archive](https://www.vancouverisawesome.com/tri-city-news-archive)
- Freshet News publishes a dated "What's On" events column (e.g. "What's On: Dec. 5, 2026") that appears in its main RSS feed. VERIFIED. — [Freshet feed](https://www.freshetnews.ca/feed/)
- CityNews Vancouver has an events calendar whose alternate views/exports are disallowed in robots.txt (`/events/action~*/`, `ai1ec_exporter_controller`). VERIFIED. — [CityNews robots.txt](https://vancouver.citynews.ca/robots.txt)
- Chamber events (`business.tricitieschamber.com/events/calendar`) are behind a Cloudflare challenge (403). VERIFIED. — [Chamber events calendar](https://business.tricitieschamber.com/events/calendar)
- Breweries: Twin Sails Brewing has an empty WordPress feed; Moody Ales (`moodyales.com`) returns a 403 "Verifying your connection" challenge; Parkside (`/feed/` 404); Yellow Dog domain guess did not resolve. Brewery events are effectively Instagram/Facebook-only. VERIFIED as stated. — [Twin Sails feed](https://twinsailsbrewing.com/feed/)
- Glenayre Community Association's news page links a "Port Moody Events Newsletter DEC 2026 - JAN 2027" and seasonal event roundups. VERIFIED (link text; target not followed). — [Glenayre CA news](https://sites.google.com/a/myglenayre.ca/web/news)

### Inferences
- Practical events pipeline: parse City eCalendar list HTML + library `/events` HTML + PoMoArts events HTML + Green Team iCal + POMO Museum/PMES pages, and link (not copy) Freshet's "What's On". Everything else (breweries, Facebook-only groups, Eventbrite organizers) needs a public submission form or manual curation.
- Eventbrite could still be used lawfully through its official API if specific local organizer IDs are known (e.g. organizations that ticket through Eventbrite), since by-organizer retrieval remains; discovering "all events in Port Moody" via API is not possible.
- For City and library pages (public bodies), politeness and attribution matter more than permission; they fall under the government researcher's scope for terms.

### Gaps
- No "Explore Port Moody"/tourism site was found: `exploreportmoody.com` and `.ca` do not resolve; the City's "Discover Port Moody" section appears to fill that role. No destination-marketing organization identified.
- Whether the City eCalendar offers per-event iCal/subscription links was not confirmed (CSS classes named `ical` exist in the page, suggesting per-event export).
- Eventbrite terms of service on scraping `/d/` pages not read; POMO Museum, RibFest, Golden Spike Days, Summer Sundays event pages not parsed.
- Meetup and Eventbrite facts are from search summaries of their help/changelog pages, not direct reads.

## 6. Development/transit watchers, political blogs, councillor newsletters

### Takeaway
I found almost no independent development/transit watcher or political blog specific to Port Moody. Development coverage comes from the Dispatch, Freshet, Daily Hive Urbanized and Storeys, plus developer-run project sites; the only councillor newsletter surfaced is a Beehiiv publication (sam4pomo.beehiiv.com). This category is a genuine thin spot.

### Cited Findings
- A Port Moody councillor newsletter exists on Beehiiv at `sam4pomo.beehiiv.com` (a "Dear Friends" year-in-review issue; author not named in the snippet — likely Coun. Samantha Agtarap based on the handle, which is my inference). Search result only; NOT fetched. Beehiiv publications normally expose RSS only if the publisher enables it. — [sam4pomo Beehiiv](https://sam4pomo.beehiiv.com/p/new-year-new-things-0cd1)
- A general local election was held October 17, 2026; a search summary of the City's council page lists Lurbiecki, Knowles, Lubik, Chan, Lambert and Morrison among 2026–2030 members (NOT verified by fetch; mayor not captured). — [City of Port Moody: Council](https://www.portmoody.ca/city-government/council/)
- A mayor's task force is developing social-media communication guidelines for elected officials and candidates (search summary). — [City of Port Moody notice](https://www.portmoody.ca/news-and-notices/posts/new-task-force-will-establish-communication-guidelines-for-elected-officials-and-candidates/)
- Development coverage in the Dispatch's Port Moody section is frequent: Portwood phase re-approval (Nov 29, 2026), small-scale development (Dec 1, 2026), housing targets (Dec 2, 2026), Step Code (Nov 15, 2026), Shoreline Shuttle pilot at "$26-per-ride" (Nov 26, 2026). — [Dispatch Port Moody category](https://tricitiesdispatch.com/category/port-moody/)
- Daily Hive Urbanized feed (`https://dailyhive.com/feed/urbanized`, VERIFIED) and Storeys (`https://storeys.com/feeds/feed.rss`, VERIFIED) cover Metro Vancouver development; Daily Hive has covered the Moody Centre TOD proposal. — [Daily Hive: Moody Centre TOD](https://dailyhive.com/vancouver/moody-centre-transit-oriented-development)
- Moody Centre TOD Area Master Planning Group (consortium of nine property owners per Daily Hive) runs `https://moodycentretod.ca/` (alive; proponent site, not independent). — [moodycentretod.ca](https://moodycentretod.ca/)
- Freshet News has "Election" (132 posts), "Candidate" (217) and "Real Estate" (64) categories, queryable via its WP REST API. VERIFIED. — [Freshet WP REST categories](https://www.freshetnews.ca/wp-json/wp/v2/categories?per_page=100&_fields=id,name,slug,count)
- CBC's "Metro Matters" newsletter covers Metro Vancouver municipal politics (archive page exists; currency in 2026 not checked). — [CBC Metro Matters archive](https://www.cbc.ca/1.4750260)
- `moodycentre.ca` is a realtor marketing site ("Moody Centre — Port Moody Real Estate"), not a community association; `thetricities.ca` is a real-estate site with an empty feed. VERIFIED. — [moodycentre.ca](https://www.moodycentre.ca/)

### Inferences
- With no independent watchers, the aggregator's development/transit vertical will rely on primary government sources (council agendas, Engage Port Moody, TransLink) plus Dispatch/Freshet/Urbanized/Storeys keyword matches; that primary-source work belongs to the government-sources researcher.
- Councillor newsletters and social accounts are political speech by office-holders; including them requires an even-handed policy (all councillors or none), especially right after the October 2026 election when accounts and newsletters may have changed.

### Gaps
- No systematic check of each 2026–2030 council member's website, newsletter or social accounts was done; the council roster itself is unverified.
- No transit-rider or cycling advocacy source specific to Port Moody was identified (regional groups such as HUB Cycling's Tri-Cities committee were not researched).
- Resident advocacy groups around specific developments (Coronation Park, Moody Centre TOD, Portwood/Woodland Park) — searches returned only official and news sources; if such groups exist they are probably Facebook-only.
- Whether `sam4pomo.beehiiv.com` is still publishing after the 2026 election, and whether its RSS is enabled, is unknown.

## 7. Consolidated access matrix and lawful-aggregation notes

### Takeaway
Fourteen news feeds and eight community feeds were verified live on 2026-12-05. The two outlets that matter most for Port Moody are also the two with the most restrictive stated terms for an aggregator, so permission requests to the Dispatch and Freshet are the gating step; everything else can run on headline-plus-link from RSS with attribution, honouring robots.txt and avoiding AI rewriting of publisher text where publishers signal against it.

### Cited Findings

Verified live feeds (news):

| Source | Owner | Feed URL | Port Moody filter | Restrictions observed |
|---|---|---|---|---|
| Tri-Cities Dispatch | non-profit (Indiegraf platform) | https://tricitiesdispatch.com/feed/ (full text) | `/category/port-moody/` (HTML verified; its `/feed/` unverified due to 429) | ToU bans "aggregate, deep link, republish", scraping, databases without written consent; robots blocks GPTBot, CCBot, Google-Extended etc.; rate-limits (429) |
| Freshet News | worker co-op, non-profit | https://www.freshetnews.ca/feed/ | `/?s=%22port+moody%22&feed=rss2` | Content-Signal `search=yes, ai-train=no, use=reference`; AI crawlers disallowed |
| Vancouver Is Awesome | Lodestar (ex-Glacier) | https://www.vancouverisawesome.com/rss/local-news | keyword | robots blocks GPTBot; Cloudflare 403 on section pages |
| Daily Hive / Urbanized | ZoomerMedia | https://dailyhive.com/feed/vancouver ; https://dailyhive.com/feed/urbanized | keyword | robots header prohibits scraping/data mining/AI/commercial use without permission |
| The Province | Postmedia | https://theprovince.com/feed | keyword (tag feed stale) | AI crawlers disallowed; `/search` disallowed |
| Vancouver Sun | Postmedia | none found (HTML tag page https://vancouversun.com/tag/port-moody/) | tag page / Google News | same as above |
| CBC BC | CBC/Radio-Canada | https://www.cbc.ca/webfeed/rss/rss-canada-britishcolumbia | keyword | `/search/` disallowed |
| Global BC | Corus | https://globalnews.ca/bc/feed/ | `/?s=port+moody&feed=rss2` (tag feed stale) | `/wp-json/` disallowed |
| CTV Vancouver | Bell Media | https://www.ctvnews.ca/arc/outboundfeeds/rss/category/vancouver/?outputType=xml | keyword | AI crawlers disallowed; `/rss/` disallowed |
| CityNews Vancouver | Rogers | https://vancouver.citynews.ca/feed/ | `/?s=port+moody&feed=rss2` | Crawl-delay 10 |
| The Tyee | independent non-profit | https://thetyee.ca/rss2.xml | keyword | none material |
| Business in Vancouver | Lodestar | https://www.biv.com/rss | keyword | none (Allow: /) |
| Storeys | Storeys | https://storeys.com/feeds/feed.rss | keyword | none material |
| Google News / Bing News | Google / Microsoft | see section 1 | native query | third-party aggregator terms not reviewed |

Sources for every row are the feed/robots URLs cited in sections 1 and 3; all fetched 2026-12-05. — [Dispatch ToU](https://tricitiesdispatch.com/terms-of-use/), [Freshet robots.txt](https://www.freshetnews.ca/robots.txt), [Daily Hive robots.txt](https://dailyhive.com/robots.txt), [Vancouver Sun robots.txt](https://vancouversun.com/robots.txt), [CTV robots.txt](https://www.ctvnews.ca/robots.txt)

Closed / defunct / hazardous:
- Tri-City News (closed spring 2025; archive only), Burnaby Now and New West Record (closed; archive only), Tri-City News events calendar (gone). — [Tri City News Archive](https://www.vancouverisawesome.com/tri-city-news-archive)
- GoVolunteer.ca (redirects to Vantage Point; replaced by Volunteer Connector). — [Vantage Point](https://thevantagepoint.ca/govolunteer/)
- `volunteerconnections.net` (spam-hijacked; real CVC is `.ca`). — [spam feed](https://volunteerconnections.net/feed/)
- `portmoodymuseum.org` (HTTP 500; museum now at pomo.museum). — [POMO Museum](https://www.pomo.museum/)
- Stale feeds: Rotary (2021), Province Port Moody tag (2023), Global Port Moody tag (Sep 2025), RPSA (May 2025), CVC blog (Mar 2025). — [Rotary feed](https://portmoodyrotary.ca/feed/), [Global tag feed](https://globalnews.ca/tag/port-moody/feed/)

### Inferences
- Three tiers for lawful use: (a) permission-required before any automated use — Tri-Cities Dispatch (explicit ToU), and by its robots header Daily Hive; (b) link-and-short-excerpt acceptable per stated signals but no AI summarization/training — Freshet News, Postmedia, CTV; (c) no stated restriction beyond normal copyright — Tyee, BIV, Storeys, CBC, Global, CityNews, community-organization feeds.
- If the site uses an LLM to summarize or rewrite, it should do so only from primary/government material and from publishers who have consented; for news outlets, display the publisher's own headline, a link, the outlet name and date. This also keeps the site clear of the AI-crawler blocks, which name training/AI bots rather than ordinary feed readers but clearly express publisher intent.
- Operationally: identify the bot with an honest user-agent and contact address, honour `Crawl-delay: 10` (CityNews, Mossom Creek, CharityVillage), poll the Dispatch no more than a few times an hour (it 429s readily), and do not circumvent Cloudflare/bot challenges.
- Canada's Online News Act and Meta's resulting block do not restrict an independent site from linking to news; I found no source suggesting small aggregators are captured, but I did not research this legal question directly.

### Gaps
- Full terms-of-use text for Lodestar/VIA, Postmedia, Bell Media, Rogers, Corus, CBC and Google News RSS was not obtained; clauses on linking, excerpt length and RSS reuse for those remain unconfirmed and should be read before launch.
- Canadian copyright "fair dealing for news reporting" analysis for headline/excerpt aggregation was out of scope and not researched.
- Feed verification is a single-day snapshot (2026-12-05); longevity of the undocumented endpoints (CBC aggregate API, WordPress search feeds, City eCalendar `_List`) is not guaranteed.
