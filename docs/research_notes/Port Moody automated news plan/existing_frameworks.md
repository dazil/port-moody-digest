# Existing open-source frameworks, projects and precedents for automated local/civic news and council-meeting summarization (state as of 2026-12-05)

Method note for the report writer: repo licence / last-push / archived status below was read from the GitHub REST API on 2026-12-05 (cited as the repo URL). "Last push" is the repo's `pushed_at` timestamp (any branch), which is a good proxy for maintenance but not identical to "last release". Items I could not verify with a source in this session are listed under Gaps, not as findings.

## 1. What open-source projects exist for scraping and structuring municipal meeting data?

### Takeaway
There is a mature, still-maintained US-centric toolkit (City Scrapers, Open Civic Data/Pupa + python-legistar-scraper, Councilmatic, civic-scraper, Council Data Project), all permissively or weak-copyleft licensed, but every one of them is organised around per-site or per-vendor scrapers for US platforms (Legistar, Granicus, CivicPlus, PrimeGov, CivicClerk). None ships a scraper for Port Moody's platform; what is reusable is the architecture (schema, scheduled GitHub Actions runs, static output), not the scrapers themselves.

### Cited Findings

**City Scrapers (City Bureau, Chicago)**
- Purpose: "Scrape, standardize and share public meetings from local government websites"; community project organised and maintained by City Bureau. MIT licence. Last push 2026-11-24, 381 stars, not archived (actively maintained). — [github.com/City-Bureau/city-scrapers](https://github.com/City-Bureau/city-scrapers/)
- `city-scrapers-template` is the repo intended for starting a project in another area: MIT, Python, last push 2026-08-26. It uses GitHub Actions for testing and running scrapers; a cron workflow runs all scrapers daily and writes output to S3, Azure or GCS; a separate archive workflow submits all scraped URLs to the Internet Archive Wayback Machine. — [github.com/City-Bureau/city-scrapers-template](https://github.com/city-bureau/city-scrapers-template)
- `city-scrapers-core` (shared Scrapy plumbing, published on PyPI): MIT, Python, last push 2026-11-13; install notes point to python-legistar-scraper for Legistar sources. — [github.com/City-Bureau/city-scrapers-core](https://github.com/City-Bureau/city-scrapers-core); [PyPI](https://pypi.org/project/city-scrapers-core/0.2.3)
- A web search for City Scrapers spiders targeting eSCRIBE or CivicWeb found none mentioned. — [City Bureau City Scrapers page](https://citybureau.org/city-scrapers)
- City Bureau's own position on AI: Documenters capture nuance AI cannot replicate; many local meetings are never recorded at all, so AI transcription cannot cover them; City Bureau is piloting its first generative-AI product to help Documenters draw on past meeting notes to prepare for upcoming meetings (i.e. AI as prep aid, not as author). — [City Bureau: Why AI will never replace Documenters](https://citybureau.org/notebook/why-ai-will-never-replace-documenters); [City Bureau notebook, 2025-06-24](https://citybureau.org/notebook/2025/6/24/ai-is-increasingly-shaping-local-journalism-how-do-we-keep-people-at-the-center)
- A 2025 study of 46 meetings in Grand Rapids found Documenters' (human) summaries more readable and useful to the public than official agency minutes. — [Brechner Center, 2025-04-03](https://brechner.jou.ufl.edu/2025/04/03/study-documenters-empower-citizen-governance/)

**Open Civic Data / Pupa / python-legistar-scraper**
- `opencivicdata/pupa`: "framework for scraping legislative/government data"; BSD-3-Clause; Python; last push 2026-11-13; 91 stars; not archived. — [github.com/opencivicdata/pupa](https://github.com/opencivicdata/pupa)
- `opencivicdata/python-legistar-scraper`: "Scrapes municipal data from Legistar websites"; BSD-3-Clause; last push 2026-11-06; 53 stars. Only useful for Legistar municipalities. — [github.com/opencivicdata/python-legistar-scraper](https://github.com/opencivicdata/python-legistar-scraper)
- `opencivicdata/ocd-division-ids` (canonical jurisdiction identifiers, includes `country-ca.csv`): last push 2026-12-02; 186 stars. — [github.com/opencivicdata/ocd-division-ids](https://github.com/opencivicdata/ocd-division-ids)
- `datamade/scrapers-us-municipal` (pupa scrapers for US cities): MIT; last push 2023-04-28 (stale). — [github.com/datamade/scrapers-us-municipal](https://github.com/datamade/scrapers-us-municipal)

**Councilmatic (DataMade)**
- `datamade/django-councilmatic`: "Django app providing core functions for *.councilmatic.org"; MIT; last push 2026-11-19; not archived. — [github.com/datamade/django-councilmatic](https://github.com/datamade/django-councilmatic)
- `datamade/chi-councilmatic` (Chicago instance, "keep tabs on Chicago city council"): MIT; last push 2026-10-23. — [github.com/datamade/chi-councilmatic](https://github.com/datamade/chi-councilmatic)
- A Toronto Councilmatic fork of the Canadian scrapers exists but is dead: `tor-councilmatic/scrapers-ca`, MIT, last push 2017-02-04. — [github.com/tor-councilmatic/scrapers-ca](https://www.github.com/tor-councilmatic/scrapers-ca)

**civic-scraper (Big Local News, Stanford)**
- "Tools for downloading agendas, minutes and other documents produced by local government"; Python; last push 2026-09-11; 83 stars; GitHub reports licence as NOASSERTION (a licence file exists but is not auto-classified — check the repo before reuse). — [github.com/biglocalnews/civic-scraper](https://github.com/biglocalnews/civic-scraper)
- Supported platform modules in `civic_scraper/platforms/` as of 2026-12-05: `civic_clerk`, `civic_plus`, `digital_tow_path`, `granicus`, `legistar`, `primegov`. No eSCRIBE, CivicWeb/iCompass or GHD module. — [civic-scraper platforms directory](https://github.com/biglocalnews/civic-scraper/tree/master/civic_scraper/platforms)

**Council Data Project (CDP)**
- `cdp-backend`: "Data storage utilities and processing pipelines used by CDP instances"; MPL-2.0; Python; last push 2026-02-11; 27 stars; not archived. Every CDP deployment uses this library. v4.0.0 swapped Google Speech-to-Text for Whisper; v4.1.x added a "reduced complexity pipeline" and prep for matter text extraction. — [github.com/CouncilDataProject/cdp-backend](https://github.com/CouncilDataProject); [release notes mirror](https://github-redirect.dependabot.com/CouncilDataProject/cdp-backend/releases)
- `cookiecutter-cdp-deployment` (template to stand up a new instance): MPL-2.0; last push 2025-10-06. — [github.com/CouncilDataProject/cookiecutter-cdp-deployment](https://github.com/CouncilDataProject/cookiecutter-cdp-deployment)
- `cdp-frontend` (TypeScript component library + web app): MPL-2.0; last push 2023-11-06 (stale for 3 years). — [github.com/CouncilDataProject/cdp-frontend](https://github.com/CouncilDataProject/cdp-frontend)
- `cdp-scrapers`: MPL-2.0; last push 2024-08-11. Instance scrapers present: Atlanta, Houston, King County, LA City, Portland, Seattle — all US; no Canadian instance. — [github.com/CouncilDataProject/cdp-scrapers](https://github.com/CouncilDataProject/cdp-scrapers/tree/main/cdp_scrapers/instances)
- The flagship Seattle instance repo was last pushed 2024-04-01. — [github.com/CouncilDataProject/seattle](https://github.com/CouncilDataProject/seattle)
- A 2022 project update reported deployments for 18+ councils but a reduced team; a package-health page lists a single maintainer for cdp-backend. — [Open Collective updates](https://opencollective.com/council-data-project/updates); [socket.dev cdp-backend](https://socket.dev/pypi/package/cdp-backend/overview/4.1.3/tar-gz)
- Peer-reviewed description of the system (JOSS paper) and an arXiv paper exist. — [JOSS 10.21105/joss.03904](https://joss.theoj.org/papers/10.21105/joss.03904.pdf); [arXiv 2204.09110](https://www.arxiv.org/pdf/2204.09110)

**Open States (state level, for comparison)**
- `openstates/openstates-scrapers`: GPL-3.0; last push 2026-12-04; 929 stars. US states only; not municipal. — [github.com/openstates/openstates-scrapers](https://github.com/openstates/openstates-scrapers)

**Building blocks for an audio/transcript pipeline**
- `openai/whisper`: MIT; last push 2026-08-31; 114k stars. — [github.com/openai/whisper](https://github.com/openai/whisper)
- `m-bain/whisperX` (word-level timestamps + speaker diarization): BSD-2-Clause; last push 2026-11-21; 26.5k stars. — [github.com/m-bain/whisperX](https://github.com/m-bain/whisperX)

### Inferences
- Maintenance ranking by evidence: City Scrapers, Pupa/python-legistar-scraper and Councilmatic are clearly alive (pushes in Oct–Nov 2026). CDP is in low-maintenance mode: backend touched Feb 2026, but frontend (2023), scrapers (2024) and the Seattle instance (2024) are stale and the team is described as one maintainer. Adopting CDP wholesale would mean inheriting an unmaintained React frontend and a Firebase/GCP-coupled stack.
- CDP is architecturally the closest precedent to "fully automated council coverage" (video in → Whisper transcript → searchable site, deployed via cookiecutter + GitHub Actions), so its pipeline design is worth studying even if not forked. MPL-2.0 is file-level copyleft and is compatible with borrowing modules into a differently-licensed project.
- City Scrapers' template is the best pattern for the *scheduling and archival* layer of a zero-budget project: daily GitHub Actions cron, JSON output to object storage, automatic Wayback Machine submission of source documents (useful for provenance/citation permanence on a news site).
- For a single municipality (one council, a handful of committees), the multi-jurisdiction abstractions of Pupa/OCD (jurisdictions, divisions, bills, votes) are heavier than needed; the OCD *Event* schema and City Scrapers' meeting schema are still useful as field checklists.

### Gaps
- OpenTowns and "Open Council Network" (named in the brief): no sources retrieved this session; status, licence and reusability unverified.
- City Scrapers' meeting JSON schema fields and the full list of cities with active forks were not fetched; consult the docs at cityscrapers.org.
- civic-scraper's exact licence text (GitHub reports NOASSERTION) was not read.
- MeetingBank (benchmark dataset of US city council meetings with transcripts and reference summaries) was not retrieved this session; its licence and exact size are unverified. It is US-only and is a research benchmark, not a deployable tool.
- I did not verify which municipalities currently run live Councilmatic or CDP instances in 2026.

## 2. Which Canadian projects exist?

### Takeaway
Canada has well-maintained open-source civic *identity* infrastructure (Open North's scrapers-ca and Represent boundary data; OpenParliament.ca for the federal level) but essentially nothing open-source for municipal *meeting* content, and nothing covering Port Moody specifically. No open-source AI council summarizer for a Canadian city was found; the only BC "AI local news" precedent found is a negative one (Surrey Speak).

### Cited Findings
- `opencivicdata/scrapers-ca` — "Canadian legislative scrapers", built on Pupa; MIT; copyright Open North Inc. (2013); Python; last push 2026-10-05; 36 stars; not archived. — [github.com/opencivicdata/scrapers-ca](https://www.github.com/opencivicdata/scrapers-ca)
- BC jurisdictions with a scraper directory in scrapers-ca as of 2026-12-05: `ca_bc` (province), Abbotsford, Burnaby, Coquitlam, Kelowna, Langley, Langley City, New Westminster, Richmond, Saanich, Surrey, Vancouver, Victoria. **Port Moody is not included.** — [scrapers-ca repo root](https://github.com/opencivicdata/scrapers-ca)
- Open North's Represent docs: `scrapers_ca_app` wraps scrapers-ca, which contains HTML and CSV scrapers; municipal scrapers are named by ISO 3166-2:CA code + census name (e.g. `ca_on_toronto`). Open North prefers CSV feeds over HTML scrapers because HTML scrapers are more expensive to maintain, and asks municipalities with open data catalogues to publish CSVs. — [represent-canada wiki](https://github.com/opennorth/represent-canada/wiki/Tasks%3A-Represent-CSV-Schema)
- `opennorth/represent-canada` — "Point or postcode to electoral district service for Canada, its provinces and municipalities"; MIT; last push 2025-08-29; 70 stars. — [github.com/opennorth/represent-canada](https://github.com/opennorth/represent-canada)
- `opennorth/represent-canada-data` — digital electoral boundary files; last push 2026-10-24; licence NOASSERTION on GitHub (per-dataset licences). — [github.com/opennorth/represent-canada-data](https://github.com/opennorth/represent-canada-data)
- `michaelmulley/openparliament` (OpenParliament.ca, federal Hansard/bills/votes site): AGPL-3.0; last push 2026-12-05 (same day as this research — very active); 312 stars. Federal only. — [github.com/michaelmulley/openparliament](https://github.com/michaelmulley/openparliament)
- Older Open North municipal scraper work exists (`opennorth/mycityhall-scrapers`). — [github.com/opennorth/mycityhall-scrapers](https://github.com/opennorth/mycityhall-scrapers)
- A Vancouver hackathon project ("Fusion Project" on Devpost) built a map-based app that downloads Vancouver City Council PDF minutes and summarises them with Google Gemini; it is a third-party student-style project and the page does not establish an open licence or ongoing maintenance. — [Devpost: fusion-project](https://devpost.com/software/fusion-project)
- A web search for Canadian cities with open-source AI council-meeting summaries returned no such project; the City of Vancouver's own AI work is an after-hours information chatbot (launched March 2025), not meeting summaries. — [City of Vancouver news, March 2025](https://vancouver.ca/news-calendar/new-ai-chatbot-improves-access-to-city-information-march-2025.aspx)
- GitHub repository search (2026-12-05) for "council meeting summarizer canada" returned 0 repositories. — [GitHub search](https://github.com/search?q=council+meeting+summarizer+canada&type=repositories)
- BC precedent (negative): "Surrey Speak", an anonymous AI-run "local news" site, published a false story in Feb 2026 that Vancouver mayoral nominee William Azaroff had resigned as OneCity executive director over old tweets (he never held the role); the story stayed up 10 days and was removed with no retraction. It also ran a false claim that Delta Amazon workers won a raise via collective bargaining, and AI-generated images presented as a robbery victim and as murder victim Melissa Blimkie. The Investigative Journalism Foundation linked the site to AI company ADGTech (which denies editorial control). NewsGuard says such sites typically scrape reputable outlets and summarise without credit, and has catalogued 2,600+ AI-generated news sites. — [The Tyee / IJF, 2026-03-03](https://thetyee.ca/News/2026/03/03/Surrey-Local-News-Site-AI/); [IJF original](https://theijf.org/article/inside-surrey-speak-ai)
- National Canadian precedent: "We News" uses labelled AI "journalists" to repurpose international, national, provincial and local news in 100+ Canadian cities; federal AI minister Evan Solomon's office responded that "Canadians deserve to know when the information they consume has been generated or altered by AI." — [Global News](https://globalnews.ca/news/12086525/ai-journalists-canada/)
- BC municipal context: New Westminster city hall struck an AI working group (municipal use of AI, not news). — [BC FIPA](https://fipa.bc.ca/new-westminster-city-hall-strikes-ai-working-group/)

### Inferences
- scrapers-ca's maintained purpose is feeding the Represent API with elected-official rosters and contact details ("legislative scrapers", CSV-preferred), not meetings/agendas/votes. Its reusable value for Port Moody is (a) the OCD division ID for the city and (b) the pattern for a small `ca_bc_port_moody` people scraper (mayor + 6 councillors) — a nice upstream contribution, but not a meeting pipeline.
- Neighbouring Coquitlam, Burnaby and New Westminster already have scrapers-ca entries; adding Port Moody would be low effort and gives a canonical councillor list for speaker-name validation in summaries.
- The Surrey Speak case, covered by The Tyee and the IJF in the same media market, means a Port Moody AI news site will be read against that backdrop. The specific failure modes were: rewriting other outlets' stories instead of primary documents, anonymous ownership and fake bylines, AI-generated images of real people/events, and no correction process. A project built on primary council documents with named ownership, visible AI labelling, source links and a corrections log is differentiated on every one of those axes.
- OpenParliament.ca (AGPL, solo-maintained for 15+ years, still pushed daily) is the best Canadian evidence that a single-maintainer, document-derived civic site can be durable.

### Gaps
- CivicTechYVR / Civic Tech Vancouver projects: no project list was retrieved; I could not confirm any active Metro Vancouver council-data project. Not found is not the same as non-existent — the group's project board should be checked directly.
- Code for Canada / Civic Tech Toronto council projects (e.g. Toronto Councilmatic successors, Toronto meeting-monitor tools): not verified this session.
- Represent API current rate limits/terms and whether Port Moody councillors are already present via a CSV feed: not checked.
- Whether any commercial vendor (e.g. US meeting-intelligence services) already indexes Port Moody meetings: not checked.
- J-Source coverage of AI in Canadian local news was not retrieved.
- Existing human-staffed Tri-Cities outlets and their terms of use (relevant to any aggregation component) are outside this note's scope and were not researched here.

## 3. What AI-driven local news / council summarization projects exist, and what can be learned (successes, failures, controversies)?

### Takeaway
The projects that have earned trust (citymeetings.nyc, OpenCouncil in Greece, Civic Sunlight, LocalLens, CDP) all work from primary meeting video/documents, link every claim back to a timestamp or source, and are positioned as leads or records rather than finished journalism; the scandals (Hoodline, NewsBreak, Good Daily, Surrey Speak) all come from rewriting other outlets' reporting at scale with fake or absent bylines and no verification. Only OpenCouncil (AGPL-3.0, very active) and CDP (MPL-2.0, low activity) are open source.

### Cited Findings

**Primary-source meeting tools (mostly positive precedents)**
- OpenCouncil (Greece, by Schema Labs): digitises, transcribes and makes municipal council meetings searchable; features include speaker identification via voiceprints, AI-generated summaries, and an AI chat assistant using Anthropic's Claude; public API and an MCP server at opencouncil.gr/mcp. Code AGPL-3.0 at `schemalabz/opencouncil`. — [civictech.guide listing](https://civictech.guide/projects/opencouncil); [OECD.AI policy navigator (Chania)](https://oecd.ai/en/dashboards/policy-initiatives/opencouncil-subnational-municipality-of-chania)
- OpenCouncil repo status: AGPL-3.0; TypeScript; last push 2026-12-04; 75 stars; not archived (actively developed). Docs site exists. — [github.com/schemalabz/opencouncil](https://github.com/schemalabz/opencouncil); [docs](https://www.mintlify.com/schemalabz/opencouncil)
- OpenCouncil started with Greek municipalities; adaptation beyond Greece is described as a future plan. The team has published on fine-tuning ASR for Greek council audio. A derived transcript dataset on Hugging Face is under "other" licence terms (OpenCouncil Terms of Use), separate from the AGPL code. — [OECD.AI](https://oecd.ai/en/dashboards/policy-initiatives/opencouncil-subnational-municipality-of-chania); [Schema Labs Substack (ASR fine-tuning)](https://schemalabs.substack.com/p/asr-finetuning); [HF dataset glossAPI/OpenCouncil](https://huggingface.co/datasets/glossAPI/OpenCouncil)
- citymeetings.nyc: solo project by Vikram Oberoi covering NYC City Council (and the Charter Revision Commission); has published chaptered, summarised meeting segments within 24 hours since August 2024. Uses Deepgram for transcription and speaker identification; the creator openly documents two error classes — mistranscriptions and misdiarizations (wrong speaker attribution) — and states that summaries attribute claims to speakers rather than asserting them. Not found to be open source. — [citymeetings.nyc About](https://citymeetings.nyc/about/); [citymeetings.nyc FAQ](https://citymeetings.nyc/faq/)
- LocalLens: third-party AI tool that transcribes and summarises local government meetings, with keyword search, custom alerts and annotated transcripts. Chalkbeat uses an enterprise account to monitor about 80 school districts in 30 states. Chalkbeat editor Eric Gorski: "It is a tip, and similar to getting a tip, you need to check it out. You need to confirm the accuracy," and "we're not trusting AI to get these things right." — [Nieman Lab, March 2025](https://niemanlab.org/2025/03/local-newsrooms-are-using-ai-to-listen-in-on-public-meetings)
- Chalkbeat's in-house tool (built by Civic News Company with an American Journalism Project Product & AI Studio grant) was scrapped in favour of LocalLens: it struggled to identify individual speakers, output was "far from polished", and small prompt changes needed engineering help. — [Nieman Lab, March 2025](https://niemanlab.org/2025/03/local-newsrooms-are-using-ai-to-listen-in-on-public-meetings)
- Civic Sunlight (Maine; co-founded by Tom Cochran, former CTO of The Atlantic): multi-model system that summarises municipal livestreams and emails a roundup; raw ASR is treated as a "dirty transcript" that is cleaned and then run through automated fact-checks of proper nouns and names; summaries link to video timestamps. Partner Midcoast Villager says "The Maine accent has been a challenge" and that it "probably is not as good as a junior reporter"; reporters must independently confirm anything before publication. — [Nieman Lab, March 2025](https://niemanlab.org/2025/03/local-newsrooms-are-using-ai-to-listen-in-on-public-meetings); [CJR on Civic Sunlight](https://www.cjr.org/analysis/ai-local-news-civic-sunlight-maine.php)
- The American Journalism Project's 2025 field guide vets AI vendors for local newsrooms, including meeting tools Local Lens, SeeGov and City Meetings NYC. — [Nieman Lab, October 2025](https://www.niemanlab.org/2025/10/the-american-journalism-projects-new-field-guide-vets-ai-vendors-for-local-newsrooms/)
- Earlier framing piece: "AI will soon be able to cover public meetings. But should it?" — [Nieman Lab, June 2023](https://www.niemanlab.org/2023/06/ai-will-soon-be-able-to-cover-public-meetings-but-should-it/)
- Academic framing on combining Documenters-style participation with AI. — [Knight First Amendment Institute](https://knightcolumbia.org/content/participatory-journalism-and-its-potential-in-ai-assisted-local-news)
- Gazette's "CivIQ" is cited as another product automating analysis of council meetings (surfaced in search summary; details not verified). — [Google News Initiative story](https://newsinitiative.withgoogle.com/resources/stories/ai-brings-5x-boost-to-local-news/)

**Aggregation / rewrite operations (negative precedents)**
- Hoodline: AI-generated local news under AI personas whose names, beats and cities were randomly assigned, per the CEO; sites heavy on arrest stories and police PR. — [Nieman Lab, June 2024](https://www.niemanlab.org/2024/06/whats-in-a-byline-for-hoodlines-ai-generated-local-news-everything-and-nothing/)
- Hoodline published an AI-generated article that falsely accused the San Mateo County District Attorney of murder (a headline/entity conflation between the prosecutor and the accused). — [Futurism](https://futurism.com/ai-accuses-district-attorney-of-murder)
- CNN reported on the Hoodline network publishing AI-written articles under fake bylines, with experts raising alarm. — [CNN via ABC17, 2024-05-30](https://abc17news.com/money/cnn-business-consumer/2024/05/30/a-national-network-of-local-news-sites-is-publishing-ai-written-articles-under-fake-bylines-experts-are-raising-alarm/)
- NewsBreak: a Reuters investigation found at least 40 inaccurate AI-generated stories since 2021, many under made-up bylines, including an entirely fictitious Christmas Day shooting in New Jersey that forced local police to issue a statement; NewsBreak blamed source material and removed articles after complaints. — [AI Incident Database: NewsBreak](https://incidentdatabase.ai/entities/newsbreak/); [Dan Kennedy summary of Reuters](https://dankennedy.net/tag/newsbreak)
- Good Daily: one person (engineer Matthew Henderson, company founded 2023) ran AI-generated local newsletters in 355 towns across 47 US states with no original reporting; publishers rejected his claim that he benefits them by sending traffic (one called it "horseshit"). — [Nieman Lab, January 2025](https://www.niemanlab.org/2025/01/inside-a-network-of-ai-generated-newsletters-targeting-small-town-america/); [Nieman Lab list, February 2025](https://niemanlab.org/2025/02/the-nearly-full-list-of-good-dailys-ai-generated-local-newsletters)
- The News/Media Alliance sent Good Daily a letter demanding it stop scraping members' content and noting it does not disclose how it obtains publishers' content. — [News/Media Alliance](https://www.newsmediaalliance.org/news-media-alliance-challenges-ai-newsletter-creator/)
- Local reaction example: Colorado outlets covered being "targets of AI-generated newsletters from NYC". — [KUNC, 2025-02-09](https://www.kunc.org/news/2025-02-09/two-colorado-cities-are-targets-of-ai-generated-newsletters-from-nyc)
- In July 2025, 6AM City announced it had bought Good Daily, keeping human editors on its core newsletters and treating the AI newsletters as "seed markets" (reported in search summary of Nieman Lab coverage). — [Nieman Lab Good Daily tag](https://www.niemanlab.org/readingtag/good-daily/)
- A claim that Good Daily used fabricated testimonials and concealed AI use appears on Media Bias/Fact Check; not confirmed against a primary source here — treat with caution. — [MBFC: Good Day Port Angeles](https://mediabiasfactcheck.com/good-day-port-angeles-bias-and-credibility/)
- Surrey Speak (BC, 2026): see section 2. — [The Tyee / IJF](https://thetyee.ca/News/2026/03/03/Surrey-Local-News-Site-AI/)

### Inferences
- Why the scandals happened, by mechanism: (1) *wrong inputs* — rewriting other outlets' or social-media content, so errors and satire propagate and the original reporters are uncredited (NewsBreak, Good Daily, Surrey Speak); (2) *entity conflation in headlines/ledes* — the model attaches an act to the wrong named person (Hoodline DA "murder", Surrey Speak's Azaroff "resignation"); (3) *fabricated authority* — fake bylines/personas and AI images of real people; (4) *no human or automated verification and no correction path* — errors stay up for days and are silently deleted; (5) *scale over locality* — hundreds of towns run by one person with no local accountability.
- Design rules implied for Port Moody: summarise only primary sources (agenda packages, minutes, staff reports, meeting video); never generate images of people or events; attribute every claim to a document page or video timestamp; run an automated named-entity check against a canonical list of councillors/staff/street names (Civic Sunlight's practice); treat motions/votes as structured data extracted from minutes rather than free-text generation; publish a visible AI disclosure, a named responsible human, and a public corrections log.
- Speaker diarization/attribution is the consistently reported weak point (citymeetings.nyc, Chalkbeat's scrapped tool, Civic Sunlight's accent problem). For Port Moody, official minutes (which record movers, seconders and votes) and the agenda's item structure should be the backbone, with video transcript used for colour and timestamps, not for who-said-what claims without verification.
- "Fully automated with no human check" is exactly the configuration every trusted newsroom user rejects ("it is a tip"). A fully automated site is defensible only if it frames itself as a *record/digest of public documents* with links, not as reported news — the citymeetings.nyc/OpenCouncil framing.
- Fair-dealing and goodwill risk: aggregating local outlets' stories is what drew the News/Media Alliance letter. If the site links to local outlets at all, headline + link only (no AI rewrites) is the conservative pattern.

### Gaps
- Hamlet (US meeting-search startup), Patch's AI newsletters and Axios Local (named in the brief): no sources were retrieved this session; no verified facts to report. The Nieman Lab March 2025 piece does not mention Hamlet.
- SeeGov: named in the AJP field guide coverage only; no details gathered.
- MeetingBank dataset: not retrieved (see section 1 gaps).
- No published accuracy/error-rate measurements were found for any of the meeting-summary tools; evidence on accuracy is anecdotal (editor quotes).
- Costs per meeting for Deepgram/Whisper/LLM pipelines were not researched here.
- Whether citymeetings.nyc has released any code or prompts was not confirmed.

## 4. Are there open-source news aggregator / static-site frameworks suited to this?

### Takeaway
General-purpose publishing and feed tools are plentiful and healthy (Ghost, FreshRSS, RSS-Bridge, Huginn, Datasette), but the news-industry "platforms" (Newspack, and by extension hosted offerings) are built for staffed newsrooms with revenue operations and are a poor fit for an unattended, zero-budget, machine-written site; a static-site generator fed by a scheduled pipeline is the pattern the civic-scraper projects themselves use.

### Cited Findings
- Ghost: MIT; TypeScript/Node; last push 2026-12-05; ~56k stars; "publishing, memberships, subscriptions and newsletters". Requires a running server + database (or paid hosting). — [github.com/TryGhost/Ghost](https://github.com/TryGhost/Ghost)
- Newspack (Automattic, WordPress-based, launched March 2019 for small and mid-sized independent local publishers): plugin code is GPL-2.0-or-later and can in theory be self-deployed with no licence fee, but the supported service is commercial — Google News Initiative's directory lists revenue-share pricing (3–6% of publisher revenue, from roughly US$750/month); a 2020-era report gave US$500–2,000/month. Pricing figures conflict and may be outdated. — [Newspack about](https://newspack.com/about/); [GNI CMS directory: Newspack](https://newsinitiative.withgoogle.com/cms-providers/automattic-newspack/); [WP Tavern](https://wptavern.com/newspack-publishes-showcase-with-60-newsrooms-launched)
- The `Automattic/newspack-plugin` GitHub repo is marked **archived** as of 2026-12-05 (last push 2026-08-18; GPL-2.0). — [github.com/Automattic/newspack-plugin](https://github.com/Automattic/newspack-plugin)
- FreshRSS (self-hosted feed aggregator): AGPL-3.0; PHP; last push 2026-12-05; 16.7k stars. — [github.com/FreshRSS/FreshRSS](https://github.com/FreshRSS/FreshRSS)
- RSS-Bridge ("The RSS feed for websites missing it" — generates feeds from sites without one): Unlicense (public domain); PHP; last push 2026-12-03; 9.4k stars. — [github.com/RSS-Bridge/rss-bridge](https://github.com/RSS-Bridge/rss-bridge)
- Huginn (self-hosted agents that monitor pages/feeds and act): MIT; Ruby; last push 2026-12-05; 50.7k stars. — [github.com/huginn/huginn](https://github.com/huginn/huginn)
- Datasette (publish/explore a SQLite database on the web; useful for a public searchable archive of motions, votes, documents): Apache-2.0; last push 2026-12-04; 11.8k stars. — [github.com/simonw/datasette](https://github.com/simonw/datasette)
- City Scrapers' template demonstrates the serverless pattern: GitHub Actions cron → scraped JSON to object storage → static front end, plus automatic Wayback Machine archiving. — [city-scrapers-template](https://github.com/city-bureau/city-scrapers-template)
- The original Ruby DocumentCloud platform repo is archived (last push 2021-03-11, MIT); the service continues under MuckRock with a newer codebase (repo paths I guessed returned 404, so current repo location is unverified). — [github.com/documentcloud/documentcloud](https://github.com/documentcloud/documentcloud)

### Inferences
- For an unattended site with no editors, logins, paywall or ad stack, a CMS (Ghost, WordPress/Newspack) adds a server, a database, an attack surface and upgrade chores with no benefit; the pipeline can write Markdown/JSON and a static generator (Hugo, Astro or Eleventy) can publish to free static hosting. This matches how City Scrapers and CDP deploy.
- Newspack is the wrong tool on three counts: aimed at revenue-generating staffed newsrooms, commercial support priced far above a zero budget, and its main public plugin repo now archived (possibly consolidated elsewhere — unverified).
- If a newsletter is wanted, Ghost is the strongest open-source option but is the one component that would force a server; a static site + RSS + a free-tier mailing service is the lighter path.
- RSS-Bridge/FreshRSS/Huginn are relevant only for the *aggregation* side (watching city news releases, police releases, school district, TransLink, etc.); given the Good Daily/Surrey Speak precedents, aggregation should stay at headline-and-link level.
- Datasette is a strong fit for the "structured civic record" side (every motion, vote, bylaw, document), which is where a machine-run site can be more useful than a human outlet.

### Gaps
- Overture and Tiny News Collective (named in the brief): the search returned nothing; no verified facts on licence, status or pricing. (Tiny News Collective is, to my prior knowledge, a hosted membership programme rather than a self-hostable open-source framework — unverified.)
- Hugo/Astro/Eleventy news themes: no specific theme was evaluated; licences and maintenance vary by theme and must be checked individually.
- Planet/Venus-style feed-to-static aggregators: not researched; believed largely unmaintained (unverified).
- Whether Newspack development moved to a different repo/monorepo after the archive: not verified.

## 5. Does any existing framework already support the meeting-management platform Port Moody uses?

### Takeaway
Port Moody does not appear to use eSCRIBE, iCompass/CivicWeb, Granicus or Legistar: its meeting portal is `ecalendar.portmoody.ca`, whose documents are served from a GHD Digital-hosted eDocs API (`api.ghdcdn.com/portmoody-edocs`), and no open-source framework found has a scraper for it. The good news is the portal is technically simple: meeting "Detail" URLs return the agenda PDF directly, the PDFs are tagged/accessible, and posting timing is predictable.

### Cited Findings
- The City's council portal is a calendar at ecalendar.portmoody.ca hosting agendas, minutes and video for council and committee meetings; live stream at portmoody.ca/watchlive; council meets by Zoom webinar/hybrid. — [portmoody.ca/councilmeetings](https://portmoody.ca/councilmeetings); [portmoody.ca/watchlive](https://www.portmoody.ca/watchlive)
- Publication timing: agendas are posted the Friday before a meeting; videos by approximately 3 pm the day after the meeting; minutes after adoption at the next council meeting. — [portmoody.ca/councilmeetings](https://portmoody.ca/councilmeetings)
- The City publishes its own human-written "Council Highlights" pages that point to the agenda package and on-table package. — [portmoody.ca/council-highlights](https://portmoody.ca/council-highlights)
- Direct test (2026-12-05): fetching a meeting Detail URL (Regular Council, 2025-10-14) returned HTTP 200 with a ~297 KB **PDF** (`%PDF-1.7`, title "Regular Council Agenda", author "Legislative Services Dept.", produced with iTextSharp, tagged PDF/UA structure), not an HTML page. The URL pattern is `/meetings/Detail/{YYYY-MM-DD-HHMM}-{Meeting-Name}/{GUID}`. — [ecalendar.portmoody.ca example](https://ecalendar.portmoody.ca/meetings/Detail/2025-10-14-1900-Regular-Council/ad6d00bc-5e59-4e14-9914-b3720009a8a6)
- Inside that agenda PDF, report/attachment hyperlinks point to `https://api.ghdcdn.com/portmoody-edocs/v1/eDocs/Get?docnumber=NNNNNN` (GHD Digital CDN); the strings "escribe", "civicweb", "icompass", "granicus", "youtube", "vimeo" and "swagit" do not appear in the document. — [same example URL](https://ecalendar.portmoody.ca/meetings/Detail/2025-10-14-1900-Regular-Council/ad6d00bc-5e59-4e14-9914-b3720009a8a6)
- Closed (in-camera) meetings also appear in the calendar under the same pattern (e.g. "Special Council to Close", 2025-10-28). — [ecalendar.portmoody.ca example](https://ecalendar.portmoody.ca/meetings/Detail/2025-10-28-1700-Special-Council-to-Close/dcda2730-f6cb-4bbb-8a90-b37f015f467a)
- Legacy video archive: 2015–2016 council meeting videos and agendas are on Swagit (`portmoodybc.swagit.com`), apparently predating the current system. — [Swagit example, 2016-01-26](https://portmoodybc.swagit.com/play/01262016-1566)
- Scraper availability by platform (GitHub, 2026-12-05): civic-scraper supports only CivicClerk, CivicPlus, Digital Towpath, Granicus, Legistar and PrimeGov. — [civic-scraper platforms](https://github.com/biglocalnews/civic-scraper/tree/master/civic_scraper/platforms)
- GitHub repository searches for "escribe scraper", "civicweb scraper" and "icompass scraper" returned 0 repositories; the only eSCRIBE hit was `rsalmond/escribe-transparency` (MIT, 0 stars, last push 2024-10-22, README is a one-line description). — [github.com/rsalmond/escribe-transparency](https://github.com/rsalmond/escribe-transparency)
- Older Granicus/Legistar video scrapers exist but are abandoned: `notpeter/legiscrape-archive` (MIT, last push 2018), `fgregg/legistar-scrape` (MIT, last push 2015). — [legiscrape-archive](https://github.com/notpeter/legiscrape-archive); [legistar-scrape](https://github.com/fgregg/legistar-scrape)
- No scrapers-ca, cdp-scrapers or city-scrapers entry for Port Moody exists (see sections 1–2). — [scrapers-ca](https://github.com/opencivicdata/scrapers-ca); [cdp-scrapers instances](https://github.com/CouncilDataProject/cdp-scrapers/tree/main/cdp_scrapers/instances)

### Inferences
- The `ghdcdn.com` host plus the `/meetings/Detail/...` URL shape indicate GHD Digital's (formerly eSolutionsGroup) municipal meeting-calendar/eDocs product. The vendor name was inferred from hostnames, not from a City statement, and should be confirmed (e.g. by viewing the HTML calendar index in a browser or asking Legislative Services).
- Because no vendor-level scraper exists, a custom Port Moody scraper is unavoidable — but it is small: enumerate the calendar listing, collect Detail GUID links per meeting (agenda, on-table package, minutes, video), download PDFs, and follow `eDocs/Get?docnumber=` links for staff reports. Tagged PDFs with headings should extract cleanly to text and give item-level structure.
- A scraper written for this GHD calendar would likely be reusable for other municipalities on the same product (many Ontario/BC towns use GHD/eSolutions sites), which is a genuine open-source contribution opportunity — best packaged as a City Scrapers-style spider or a civic-scraper platform module.
- The posting cadence defines the automation schedule: Friday agenda → "what's coming Tuesday" preview; Wednesday ~3 pm video → transcript-based recap; minutes two weeks later → authoritative votes/corrections pass.
- The City's own Council Highlights are a useful ground-truth/eval set for an AI summariser (compare what staff chose to highlight against what the model produced), and a signal that the niche for the site is depth/searchability/timeliness rather than merely "a summary exists".

### Gaps
- The HTML calendar index (`ecalendar.portmoody.ca/meetings`) could not be parsed in this session (the fetch returned no vendor markers), so I did not confirm: whether an RSS/iCal/JSON feed exists, how video is hosted in 2026 (YouTube, Zoom recording, vendor player), whether video is downloadable, or whether there is bot protection/rate limiting.
- robots.txt and terms of use for ecalendar.portmoody.ca and api.ghdcdn.com were not checked.
- Whether closed captions or official transcripts are published with the video is unknown.
- The start date of the current archive (how far back agendas/minutes go on ecalendar) is unknown.
- Copyright/licence status of City of Port Moody documents and video (municipal Crown-type copyright in BC, any open-government licence) was not researched here.

## 6. Bottom line: adopt a framework wholesale, or custom build borrowing pieces?

### Takeaway
The evidence points clearly to a small custom build that borrows patterns and components: no framework supports Port Moody's platform, the two full-stack candidates (Council Data Project, OpenCouncil) carry heavy stacks and US/Greek assumptions, and the publishing platforms target staffed newsrooms. The single strongest "adopt wholesale" candidate is OpenCouncil (AGPL-3.0, pushed the day before this research), which merits a hands-on evaluation before ruling it out.

### Cited Findings

**Evidence for adopting a framework wholesale**
- OpenCouncil is a complete, actively developed (last push 2026-12-04) open-source system doing nearly the whole target job: ingest council meetings, transcribe, identify speakers, generate summaries, searchable site, public API, MCP server, Claude-based chat. — [github.com/schemalabz/opencouncil](https://github.com/schemalabz/opencouncil); [civictech.guide](https://civictech.guide/projects/opencouncil)
- Council Data Project offers a documented, peer-reviewed, cookiecutter-deployable pipeline (video → Whisper transcript → indexed, searchable site) that has been deployed for 18+ councils. — [JOSS paper](https://joss.theoj.org/papers/10.21105/joss.03904.pdf); [Open Collective update](https://opencollective.com/council-data-project/updates)
- City Scrapers provides a ready-made template repo with CI, daily cron and archiving for a new locality, under MIT, with an active upstream. — [city-scrapers-template](https://github.com/city-bureau/city-scrapers-template)

**Evidence against wholesale adoption / for custom build**
- No existing scraper covers Port Moody's portal or its vendor; civic-scraper, cdp-scrapers, city-scrapers and scrapers-ca all lack it. — [civic-scraper platforms](https://github.com/biglocalnews/civic-scraper/tree/master/civic_scraper/platforms); [cdp-scrapers instances](https://github.com/CouncilDataProject/cdp-scrapers/tree/main/cdp_scrapers/instances); [scrapers-ca](https://github.com/opencivicdata/scrapers-ca)
- CDP's front end has not been pushed since 2023-11, its scrapers since 2024-08, its flagship Seattle instance since 2024-04; one maintainer is listed for the backend. — [cdp-frontend](https://github.com/CouncilDataProject/cdp-frontend); [cdp-scrapers](https://github.com/CouncilDataProject/cdp-scrapers); [seattle](https://github.com/CouncilDataProject/seattle); [socket.dev](https://socket.dev/pypi/package/cdp-backend/overview/4.1.3/tar-gz)
- OpenCouncil was built for Greek municipalities and Greek-language ASR, with international adaptation only a stated future plan; AGPL-3.0 obliges any modified hosted version to publish its source. — [OECD.AI](https://oecd.ai/en/dashboards/policy-initiatives/opencouncil-subnational-municipality-of-chania); [Schema Labs on ASR](https://schemalabs.substack.com/p/asr-finetuning)
- Even a funded newsroom (Chalkbeat/Civic News Company, with a dedicated engineer and AJP grant) abandoned its in-house meeting tool for a vendor because of speaker-ID problems and the engineering friction of prompt changes — evidence that the hard part is quality control, not plumbing. — [Nieman Lab, March 2025](https://niemanlab.org/2025/03/local-newsrooms-are-using-ai-to-listen-in-on-public-meetings)
- Counter-evidence that solo custom builds work: citymeetings.nyc (one developer, 24-hour turnaround since Aug 2024) and OpenParliament.ca (one maintainer, AGPL, still pushed daily). — [citymeetings.nyc About](https://citymeetings.nyc/about/); [openparliament repo](https://github.com/michaelmulley/openparliament)
- Newspack's supported offering is commercial (3–6% revenue share, from ~US$750/month per GNI) and its public plugin repo is archived. — [GNI directory](https://newsinitiative.withgoogle.com/cms-providers/automattic-newspack/); [newspack-plugin](https://github.com/Automattic/newspack-plugin)

### Inferences
- Recommended shape (custom, borrowing pieces):
  1. **Scraper**: custom spider for the GHD eCalendar/eDocs portal, structured like a City Scrapers spider (MIT core) so it can be upstreamed; schedule and Wayback-archive via the city-scrapers-template GitHub Actions pattern.
  2. **Schema**: borrow OCD Event / City Scrapers meeting fields and OCD division IDs; contribute a `ca_bc_port_moody` people scraper to scrapers-ca to get a canonical councillor roster (also feeds Represent).
  3. **Transcription**: Whisper/WhisperX (MIT/BSD) as CDP v4 does; study cdp-backend's pipeline stages rather than deploying CDP.
  4. **Summarisation/QA**: document-first (agenda package + minutes), timestamp-linked, with automated proper-noun checks (Civic Sunlight practice) and explicit error-class disclosure (citymeetings.nyc practice). Study OpenCouncil's prompts/pipeline and MCP/API design.
  5. **Site**: static generator + optional Datasette archive; no CMS.
  6. **Governance**: named owner, AI label on every item, source links, corrections log, no AI images, no rewriting of other outlets — each directly answering a documented failure (Hoodline, NewsBreak, Good Daily, Surrey Speak).
- Licence implications of borrowing: City Scrapers/Councilmatic/scrapers-ca (MIT), Pupa (BSD-3), Whisper (MIT), WhisperX (BSD-2), Datasette (Apache-2.0) impose no copyleft; CDP (MPL-2.0) is file-level copyleft; OpenCouncil and OpenParliament (AGPL-3.0) would require the whole derived service to be AGPL if code is copied — fine for a project that intends to be open source anyway, but it fixes the licence choice.
- The decisive factor is scope: one municipality, one portal, roughly 2–4 council meetings a month plus committees. At that scale the integration cost of a multi-tenant framework exceeds the cost of a few hundred lines of purpose-built scraper and pipeline code.
- A time-boxed spike on OpenCouncil is still justified: if it can ingest an arbitrary video + agenda and run in English with modest configuration, it would save the most work of any option; the risks are Greek-specific assumptions (language, administrative-body data model, integrations) and its hosting requirements.

### Gaps
- OpenCouncil's actual stack requirements (database, GPU/ASR vendor, hosting cost), English-language support and data-model portability were not examined in the repo; the "evaluate before ruling out" recommendation rests on its feature list and activity only.
- No cost model (transcription minutes/month, LLM tokens, hosting) was built here.
- I found no documented case of a *fully unattended* AI council-summary site for a single small municipality running long-term with published accuracy results; the closest (citymeetings.nyc) has an active human operator who reviews output — degree of review not verified.
- Legal questions (copyright in City documents/video, defamation exposure for automated summaries under BC law, Online News Act relevance) are outside this note and unresearched.
