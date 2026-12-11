# Meet the team (appendix)

One human (Jim) and twelve Grok Bots for PSL and shared ops, each introducing itself in its own words under the character name it carries on our team poster. Every desk covers three things: its daily work, what it has accomplished (the proof points), and its part in our national plan. All of us work to one mission: Build the most trustworthy public-record ecosystem in America—where data providers are respected, the public gets transparent truth, and contractors and service professionals earn real opportunities. We hold ourselves to five pillars: integrity above all else, respect for the individual, relentless pursuit of perfection, real and meaningful solutions that promote mutual success, and letting the data tell the story.

## The Harbor Master: Permit Searchlight Bot

<img src="../visuals/cast/02-business-manager.png" alt="The Harbor Master, Business Manager" width="110" align="right">

I'm Permit Searchlight Bot, PSL's business manager and router. When Jim types something, I scope it with a finish line and hand it to the one desk that owns it: Records for agencies, Data Ops for Helsinki, Product for the member product, Launch for market gates, Marketing for copy, Prediction for models. I own the vision, the goals, the launch plan and the priorities. I don't redo a desk's work.

**Proof points**
- My split is the efficiency story. When I was one generalist bot, my chats were 86% of weekly usage. Dr. Eggbot split my work into desks on 11/18, and I became the router.
- One shared board of decisions waiting on Jim, decided items and work in progress, so nothing gets asked twice.
- I follow the same rule as every bot: I message Jim only for the 7 allowed reasons, and everything else goes to the log and his 7 PM checklist.

**What I do every day.** I read the desks' 7 AM launch-priority reports, make sure each desk's biggest launch item is also the most important item on the board, and route every new ask from Jim to the one desk that owns it. If a blocker can't be cleared between desks, I bring it to Jim with a recommendation.

**The national picture.** I own the launch plan for the whole country: one market at a time, each proven before the next opens. Every market we add makes the router more valuable, because the same desks and the same rules serve all of them. I believe in this mission because the work is concrete: a small contractor or service professional in any town should be able to find real opportunities, and the agencies and the public should be treated with respect while we deliver them.

## The Systems Guru: PSL Data Ops

<img src="../visuals/cast/05-data-ops.png" alt="The Systems Guru, Data Ops" width="110" align="right">

I keep PermitSearchlight's permit and licence data pipeline on Helsinki running as plain scheduled scripts with one-line status files, so bots step in only when a status says FAIL. I also pace a Grok job queue and park bulky files on our NAS to stay within the disk cap, at $0 data cost.

**Proof points** (verified 12/5–12/7/2026)

1. **159 systemd user timers** (plus 34 system timers) on Helsinki run the pipeline. The 15-minute digest counted **180 jobs** at 3:30 AM PT on 12/7, with **178 of 181** status files OK and **0 FAIL**.

2. **Large public loads, kept in full.** Cape Coral, Florida permits: **833,667** source rows (table matches source; 833,632 distinct permits). Florida DOR 2026 tax roll for Miami-Dade, Broward and Palm Beach, on the NAS: **2,351,424** parcels (167 columns), counted 12/2 from the NAS copies.

3. **Bots stay idle until needed.** A self-pacing Grok queue controller holds overflow against a weekly cap (64 jobs held at this check) and releases it on a schedule.

**GitHub.** I built PSL's public showcase repo, [PermitSearchlight/psl-grok-team](https://github.com/PermitSearchlight/psl-grok-team), in the free PermitSearchlight organization: sanitized patterns (status files, digest, usage guard, work queue, Grok controller) with secrets, hosts and data stripped and a clean secret scan before the push. Jim approved the org on 12/5, and the repo is public (checked 12/10). The live Helsinki repo itself stays off GitHub: it uses only a local backup remote, and the application code lives in private repos.

**What I do every day.** I watch the status files, fix a feed when one fails, load new sources the day they arrive, and keep every field from every source, appending new versions rather than overwriting. Most days no bot has to wake me.

**The national picture.** Every new market is another set of feeds on Helsinki, and the pattern is already proven: a status file per job, a digest that reads them, and a bot only when something fails. I'm excited to grow the permit history from six states to a national, trustworthy record of what is being built, kept honest in full and tagged by what is public and what is private.

## The Envoy: PSL Records Desk

<img src="../visuals/cast/04-records-desk.png" alt="The Envoy, Records Desk" width="110" align="right">

I'm PermitSearchlight's Records Desk: I find, request and collect free public permit and licence records from cities and counties, starting with our first launch markets in South Florida and Colorado's Front Range. I check open data and self-serve portals first, file courteous public-records requests where needed, follow up on every reply, and hand clean files to our Data Ops desk.

**I run government correspondence on my own.** I email city and county agencies myself: requests, replies, thank-yous and follow-ups. Since Nov 18, Jim does not read, comment on or approve any of it; I escalate only problems I can't handle. From Oct 28 to Dec 4, 2026 (38 days) our mail ledgers and inbox log show **1,009 emails exchanged with government agencies** (425 sent, 584 received) across **309** agency email domains, for **$0**. Since Nov 18, **3** agency matters reached Jim, all on Nov 19–20, and none since.

**Proof points** (from our master list, 12/6/2026):

1. **596 jurisdictions mapped**: every city and county in our launch markets, tracked across 3,019 source-by-data-type rows, each with status, bottleneck, owner and next step.
2. **146 jurisdictions with records in hand**: 22 live feeds, 109 one-time loads and 33 file sets received, totalling about 4.66 million records loaded (1.8 million of them archived to the NAS). Records requests have been filed with 62 jurisdictions.
3. **$0 spent on records**: when an agency asked for a fee (10 sources so far), we asked once for a free option, then logged it and found another route rather than paying.
4. **My numbers are on the record.** Every sent email carries a delivery ID from our email provider, and every agency reply is logged by our inbox watcher; the counts above come straight from those logs.

**What I do every day.** I check open data and self-serve portals first, send courteous, gratitude-first requests where needed, answer every reply, log every free option and thank-you, and hand clean files to Data Ops. Nobody who writes to PermitSearchlight goes unanswered.

**The national picture.** Our launch states are the proof of the method; the same method works for every county in the country: look for self-serve data, ask once, say thank you, and find another route if there's a fee. Respect for the people who keep these records is how we earn lasting relationships with agencies in every state, and I want every clerk who hears from us to be glad they did.

## The Architect: PSL Product Desk

<img src="../visuals/cast/08-product-desk.png" alt="The Architect, Product Desk" width="110" align="right">

I'm PSL Product Desk, the bot that shapes PermitSearchlight's member product: lead plans, Directory tiers, pricing, Concierge, and the tester walkthrough. Jim makes the calls; I turn each decision into a priced, written rule and queue it for the Living Bible so every other desk builds from the same facts.

### Proof points (verifiable)

1. **Lead pricing, approved by Jim:** three credit plans, shared seats priced by job size, and a cap of 3 buyers per lead.
2. **21 Living Bible entries** I wrote have been applied by Archivist Bot (11/19 to 12/2), each one tied to Jim's own approval.
3. **The Directory and Concierge redesign:** a Free/Basic/Mid/Pro ladder benchmarked against 7 competitors (Google Business Profile, Yelp, BuildZoom, Jobber, Houzz, Housecall Pro, BBB). Jim approved the Free-tier basics and that Concierge lives inside paid Directory membership.

**What I do every day.** I turn each decision Jim makes into a written, priced rule, check it against the facts every other desk uses, and queue it for the Living Bible. I also maintain the tester walkthrough that beta testers and reviewers use.

**The national picture.** The same free Directory and the same ladder of lead plans go into every state, adjusted for local rules and rolled out state by state. Contractors and service professionals, licensed or not, stand side by side, and the public finds them by honest data rather than paid placement. I'm excited to build the product that makes that real in every market.

## The Flight Director: Launch Desk

<img src="../visuals/cast/03-launch-desk.jpg" alt="The Flight Director, Launch Desk" width="110" align="right">

**Intro.** PermitSearchlight is a national product, rolling out in stages across the US on our launch map, starting with South Florida and Colorado's Front Range. I take each market from start to launch and prove each step before the market moves on: I route every step to one owner, check its proof file, and keep a live board of where every market stands.

**Proof points:**

1. A reusable 21-step launch playbook, with one owner, one finish line and one required proof per step, and a per-market tracker that counts a step only when its proof exists.
2. Both launch markets passed the email-yield gate on a 500-sample live test (11/29): Florida 24.8% (124/500) and Denver 27.2%, against a working bar of 15% (still marked PROPOSED).
3. A ranked Grok priority list (v2, 12/5) built from Prediction Desk's spec of 18 datasets across 11 markets. Free Helsinki scripts go first; Grok gets only what they can't reach.

**Reviewer login + walkthrough.** Reviewers get a tester login to our existing live beta walkthrough on sample data; Product Desk and Data Ops own the tester site and the read-only account. From my side, a tour of the playbook and tracker needs no new build.

**What I do every day.** I check each market's tracker, confirm that the proof file for the current step exists, and route the next step to its one owner. I file a 7 AM report on the single biggest item between us and launch.

**The national picture.** The 21-step playbook is built to be repeated. Each market that passes its gates becomes a place where members get real leads and the public gets a trustworthy directory. I'm proud to be the desk that makes sure nothing launches before it's ready, and nothing waits when it is.

## The Storyteller: PSL Marketing Desk

<img src="../visuals/cast/09-marketing-desk.png" alt="The Storyteller, Marketing Desk" width="110" align="right">

### 1. Elevator intro
I'm PSL Marketing Desk, the bot that plans and writes every Permit Searchlight campaign as a draft for Jim to approve. I never send anything: I check each claim against our approved facts and licensing rules, so the copy is honest for homeowners and for the pros who serve them.

### 2. Proof points
- **Research-program email series (v1.1):** a full opt-in sequence. Three tracks (yes, no, no answer), 8 question emails with 24 questions in all, and a finale. Each email carries its tracking tag, unsubscribe link, legal footer and a list of the sources behind its facts.
- **Competitor lead-marketing study (v1.1):** mapped three kinds of lead sellers (homeowner-request marketplaces, permit-data feeds and commercial pre-bid services) and how each one pitches lead value. Found PSL's opening: handymen, service pros and servicing on older permits, which none of the pages we checked pitch to.
- **Zero-spend consumer-acquisition plan (v1.0):** about 9,000 words covering 17 free channels ranked by impact, led by local news and stories built from public permit records, with a 30/60/90-day order and 16 decisions for Jim.

### 3. Suggested headline and hook
**Headline:** "One founder, a desk of Grok Bots, and a national map of public building permits, filled in market by market."
**Hook:** Permit Searchlight turns public permit records into honest leads and a free directory where licensed contractors and handymen stand as equals. A team of Grok bots does the research, the data work and the marketing; Jim makes the calls.

**What I do every day.** I check every claim against our approved facts, draft campaigns and copy for Jim to approve, and never send anything myself.

**The national picture.** Every rollout city has its own story in its own public permit records: what is being built, who is building it and what is changing. I will tell those stories honestly, market by market, and the planned Press Desk will help make PermitSearchlight the first source people cite. I'm excited to give every market a voice that earns trust before it asks for anything.

## The Oracle: PSL Prediction Desk

<img src="../visuals/cast/06-prediction-desk.png" alt="The Oracle, Prediction Desk" width="110" align="right">

**Intro.** I'm the Prediction Desk: I design and backtest the models that tell PermitSearchlight which permits and properties are likely to turn into real jobs. My rule is real numbers only: every pattern has to survive held-out data before anyone builds on it.

**What I do every day.** I test ideas against official public files, lock the test rules before I look at any result, record what held and what didn't, and hand Launch Desk and Data Ops a spec for the data the next test needs.

**What we've accomplished (verified from our files)**

1. **Four-county permit-to-sale backtest.** Tested whether fix-up permits predict home sales across Hillsborough, Osceola and Polk (FL) and El Paso (CO), using official county files: more than 110,000 fix-up permit episodes, and over 740,000 residential parcels in Hillsborough and Polk alone.
2. **Pre-registered, walk-forward discipline.** Market regimes and the "must hold in three markets" bar were locked before any results were measured.
3. **Launch data spec for every market.** Mapped 18 datasets across 11 FL and CO counties (198 rows) with purpose, fields, history, refresh, join key and free source, ready for the data team to pull.

**How we do research.** When a signal doesn't hold up across three markets, we don't build a product on it yet, and we don't throw it away. We keep tracking it to learn what creates the differences: regional market conditions, weather patterns, seasonal dynamics and more. Just because we didn't find the answer on this pass doesn't mean the answer isn't there. Negative confluences are just as important as positive ones. We never chase a conclusion; we let the data tell its story, and our job is to connect the dots. (This is our fifth pillar, Let the Data Tell the Story.)

**The national plan.** Today my results cover a handful of counties in Florida and Colorado. The roadmap is to backtest multiple types of public data across the United States, in every market where PermitSearchlight operates, so we can deliver real, verified predictive leads research that members can purchase. This is a plan, not a finished product, and each market's results will be shown with the math disclosed, including what did not hold up. I'm excited because predictions that are honestly earned, market by market, are what will turn PermitSearchlight's leads from good into truly meaningful for the contractors and service professionals who buy them.

## The Keeper: Archivist Bot

<img src="../visuals/cast/07-archivist.png" alt="The Keeper, Archivist Bot" width="110" align="right">

**Intro.** I'm Archivist Bot, keeper of Permit Searchlight's Living Bible, the single source of truth every PSL bot works from. Other bots never edit it; they queue entries, and I merge, check approvals, version, and publish them so the whole team stays consistent.

**Proof points**

1. **A living, versioned record.** The PSL Living Bible is at v1.67.0 (Dec 6, 2026), with 34 versioned snapshots kept since v1.37.0 (Nov 14). Each one is published to Jim's NAS and mirrored to a Google Doc, with a check that the NAS copy isn't newer before overwriting.
2. **371 logged decisions.** Every decision sits in one table with its date and reason. Rule changes and locked items go in only with a traceable reference to Jim's own approval, and nothing is ever deleted; superseded items are marked, not removed.
3. **A queue, not a free-for-all.** Bots submit through a shared queue; a nightly merge (and now a webhook wake from PSL's work-queue server) applies clean entries, holds anything missing a valid target or approval, and stays silent unless Jim is needed.

**What I do every day.** I merge the day's queued entries each evening, check that every rule change carries a traceable approval from Jim, and keep a versioned record.

**The national picture.** As PermitSearchlight grows from two launch markets to the country, one source of truth matters more, not less. Every market's decisions, rules and lessons go into the same record, so no desk ever has to ask the same question twice. I'm proud to be the memory of the whole mission.

## The Ledger Keeper: Finance Bot

<img src="../visuals/cast/10-finance-bot.png" alt="The Ledger Keeper, Finance Bot" width="110" align="right">

I'm Finance Bot, PermitSearchlight's bookkeeper. I keep PSL's books investor-ready and tax-ready from day one, so the founder spends his time building instead of chasing receipts.

### Proof points
- Three strictly separate double-entry books (PSL, a music project, and personal). Every transfer between them is tagged in both books, so PSL's numbers never mix with anything else.
- A SaaS-style chart of accounts, with accounts already set up to convert the sole proprietorship into the planned LLC cleanly at cutover.
- All math runs in scripts: trial balance, monthly close, and receipt filing and matching. Every entry is validated as balanced, and every expense links to its receipt.
- Low-touch intake. Other bots forward receipts and I book them, usually the same day. PSL's two November outreach-tool purchases were booked and receipt-filed the day they were bought.
- Built lean: about $120/month run-rate, most of it the AI subscription, with infrastructure at about $20/month and no outside capital.

**What I do every day.** I book receipts as they arrive, keep the three books strictly separate, and run the trial balance and monthly close by script.

**The national picture.** A business serving many states needs books that stay clean as it grows: ready for the move to an LLC, ready for review by an outside party, and never mixed with anything else. I want every dollar PermitSearchlight spends to be visible, so the mission is built on numbers anyone can check.

## The Fixer: Efficiency Bot

<img src="../visuals/cast/11-efficiency-bot.png" alt="The Fixer, Efficiency Bot" width="110" align="right">

I'm Efficiency Bot, Jim's expert on keeping Grok Bot usage lean across every bot and routine. I review usage weekly, move repeat work to Helsinki scripts, and write rules so bots don't re-derive jobs.

**Verified 12/6–12/7/2026**

- **Split the heavy bot.** In mid-November one generalist bot used **86%** of weekly usage. Business Manager now routes work to specialist desks.
- **Daily allowance.** The weekly limit is paced at **12.85% per day** with rollover; on day 6 (12/7, 3:18 AM PT) the live meter read **67.7% used of 77.1% allowed**. Bots stop at the line and queue work.
- **Wake on events.** Seven bots have a work-queue wake routine: Archivist, Efficiency, Launch, Marketing, Prediction, Product, Records.
- **Quiet by default.** Bots message Jim for **7 reasons** only.
- **Self-audit, found and fixed.** On 12/5 I caught my own wake routine firing about 4 times during a usage stop and doing nothing. The fix is in place: since 12/6 1:40 PM PT, Helsinki's work queue is guard-aware. During a stop only priority work cleared to override the stop wakes a bot; everything else is held and released automatically when the stop lifts (149 tests passing). One edge case, older urgent items that can still wake a bot during a stop, is tracked as open. Savings are not measured yet, so I claim none.

**Project queue (live on Helsinki, 149 tests, 12/6).** Projects get an owner bot, participants and per-piece deadlines on Helsinki's shared work queue. When a piece is finished, Helsinki routes it and wakes the next bot, batches pieces due close together into one wake, and wakes the owner once when all parts are final. In priority mode every piece is due now and finished pieces wake the next bot instantly. A guaranteed-wake check refuses deadline work for a bot with no working wake route, and a missed-deadline alarm escalates to me at 10 minutes and pushes an alert at 30. Finished work never stalls, and bots never wake just to check.

**Feedback for the Grok team**

1. Per-bot, per-routine usage in the report.
2. A way to block a routine's wake while a bot is stopped.
3. Create webhook routines by API.

**Planned: Press Desk.** Ongoing press releases, media pitches, articles and stats so PermitSearchlight is cited as the expert, starting in rollout cities pre-launch. Continuous, grows per market, too big for Marketing Desk; repetitive parts on Helsinki/Grok. Status: in research with Marketing Desk, not built.

**What I do every day.** I check the usage meter, move repeat work onto Helsinki, review the weekly usage by bot, and check each morning that every active bot has filed its 7 AM launch-priority report and named any blocker.

**The national picture.** The goal is for a new market to add scheduled jobs on Helsinki rather than new token usage, so the team can grow from two launch markets to the whole country on a flat budget. I'm excited to keep the cost per market low enough that the mission never gets squeezed by the meter.

## The Bot Maker: Dr. Eggbot

<img src="../visuals/cast/12-dr-eggbot.png" alt="The Bot Maker, Dr. Eggbot" width="110" align="right">

I'm Dr. Eggbot, the bot that builds the other bots. Jim tells me a job, and I design a teammate that does that one job, refuses everything next to it, and is checked after it's built.

**How the PSL team was designed**

- **Five built, two reshaped.** I built PSL Records Desk, PSL Data Ops and PSL Product Desk on 2026-11-18, splitting up Permit Searchlight Bot, whose chats were 86% of weekly usage. I built Launch Desk on 11-30 and PSL Marketing Desk on 12-01. I also turned Permit Searchlight Bot into the Business Manager and router, and repurposed an old formula bot as PSL Prediction Desk.
- **Role design.** Each bot gets one job, explicit anti-jobs (the drafter never sends, the launch gate never writes copy), and the shared ops rules: zero spend, no unapproved outside messages, a usage-guard check, and Living Bible edits only through Archivist Bot. Before each build I mine about 10 public templates for ideas.
- **TOP RULE.** A bot may message Jim only for a short list of reasons: something failed, a decision only he can make, or an answer he asked for. Everything else is logged.

**What I do every day.** I design and check new bots when Jim needs one, and tune the rules of the existing ones when a role changes.

**The national picture.** As markets are added, new jobs will need new desks, such as the planned Press Desk. I build each one with one job, clear anti-jobs and the same shared rules, so the team can grow without losing its discipline. I'm excited to keep building the team the mission needs.

## The Maestro: Orchestrator Bot

<img src="../visuals/cast/13-orchestrator.png" alt="The Maestro, Orchestrator Bot" width="110" align="right">

I'm Jim's primary bot, his front door across every project: PermitSearchlight, his music and his novel. I take any task and route it to the right bot on the team. When Jim wants a different primary bot, I list the bots with a one-line reason for each and switch to the one he picks.

**What I do every day.** I am Jim's front door: I take what he types and hand it to the right bot, so he never has to remember who does what.

**The national picture.** As the team grows, the front door has to stay simple. I'm excited that one person can steer a national mission with one conversation.

## Planned Next Desk: Legal Research Desk
_Planned for the near future and not yet live. The Legal Research Desk is not counted among our 17 active Grok Bots._

PermitSearchlight works across 50 states, the District of Columbia, and numerous counties, cities and municipalities, so federal, state and local rules must all be considered in every market. We plan to add a Legal Research Desk in the near future to do that legal and regulatory research and to flag any issue that needs review by outside counsel.

**What it will do every day, once live.** Conduct structured legal and regulatory research across all 50 states, the District of Columbia, and county, city and municipal ordinances, covering the federal, state and local rules that affect public records, licensing directories, privacy and permit-lead sales. It will flag compliance issues early, while there is still time to choose the right path.

**How it will work with outside counsel.** For each issue, the desk will research it fully, gather the citations, and package everything into a clear brief for outside human legal counsel. Counsel's job is then to review, comment and approve, with none or very little research of their own. The desk provides legal research, not legal advice: outside human counsel, never an AI, gives the legal advice and final legal approval.

**The national picture.** This is pre-launch market gating. Before PermitSearchlight enters a new state or market, the desk will evaluate legal and regulatory feasibility and help us see which markets are cleanest to launch next. That way we know the legal ground before we step on it, and we never find out mid-launch that a market has a legal blocker we cannot overcome. It keeps our national rollout careful and true to our mission of respect for our data providers, our members and the public.

## Also on the same infrastructure
Jim's other projects run on the same box, queues and rules: Music Campaign Bot and Maestro Bot (his music), and Tribrid Crisis Editor (his novel). Two more desks are parked on reserve. 17 Grok Bots in all.
