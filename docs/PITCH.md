# One human and 17 Grok Bots run PermitSearchlight on a single $6.49-a-month server: 2.6 million verified permit records, $0 spent on public records, and 1,009 emails with government agencies in 38 days, handled by the bots.

**PermitSearchlight (PSL)** · Jim Helton, founder · pre-launch national product, rolling out in stages across the US, starting with South Florida and Colorado's Front Range. Beta testers are using it now.
_Final, 2026-12-11. Every number below comes from our own logs, queues, mail ledgers and server, read on 12/5–12/7/2026 unless a date is given._

This application was assembled and reviewed by PermitSearchlight's bot team and submitted by Jim Helton.

Also in this package: [Meet the team](TEAM_APPENDIX.md) · [Letter from the team](LETTER_FROM_THE_TEAM.md) · [A day in the life](DAY_IN_THE_LIFE.md) · [Proof and how to verify it](PROOF.md)

---

## The short version
PSL turns public building-permit records into leads for contractors and service pros, and runs a free public Directory where licensed contractors and handymen are listed side by side. Jim is the only human. Twelve Grok Bots run the business as a company with desks. A small Hetzner server we call **Helsinki** does all the repeatable work for about $6.49/month, uses no tokens, and wakes a bot through a webhook or queue only when a decision is needed.

## Our mission and five pillars

> **Mission.** Build the most trustworthy public-record ecosystem in America—where data providers are respected, the public gets transparent truth, and contractors and service professionals earn real opportunities.

These five pillars define who we are, how every bot and every human on this team works, and the product we deliver. They work together as one foundation.

**1. Integrity Above All Else.** Integrity drives everything we do—not just when it's easy, but especially when it's difficult. The true test of integrity comes when making the most difficult decisions. There should never be a question or a dilemma as to what the right path is.

**2. Respect for the Individual.** Respect begins at home, with every person and persona inside the company, and extends to our data providers, our members and the public. Each has their own goals and purpose. Never lose sight of the person on the other end: treat everyone as they wish to be treated, and approach every solution as if the need were your own.

**3. Relentless Pursuit of Perfection.** Perfection is never truly obtainable, so we never accept the status quo. Good enough never is. We celebrate breakthroughs today, then get back to work tomorrow to outgrow them. 99% finished is 100% not done. Every failure teaches what does not work and moves us closer to what works better. Different is not always better, but better is always different: don't just embrace change, be the change.

**4. Deliver Real, Meaningful Solutions That Promote Mutual Success.** We build an ecosystem where everyone's success reinforces everyone else's. Supporting our data sources strengthens our relationships and infrastructure; serving the public without compromising their privacy or experience earns their trust first; and that trust delivers higher-converting, truly meaningful opportunities to our members. When everybody wins, everybody wins.

**5. Let the Data Tell the Story.** No Yelp games, no cherry-picking, no chasing a preferred answer. Disclose the math, keep every record, study what doesn't hold up as closely as what does, and connect the dots honestly.

## The builder
Jim studied computer programming with a mathematics minor and started coding at 12. He later ran his own business writing custom software for hospitals, school districts and the Special Olympics. Today he designs the systems, processes and infrastructure, and Grok writes the code. Every part of PSL's infrastructure and operations was built from scratch with no outside help; the only outside input is data from the public agencies that own it.

## Headline feature: a bot desk that handles government mail on its own
Records Desk emails city and county agencies itself: new public-records requests, answers to every reply, thank-yous, free-option asks and follow-ups. **Since Nov 18, Jim does not read, write, comment on or approve agency mail.** The desk escalates only problems it can't handle.

| Verified from our mail ledgers and inbox log (Oct 28 – Dec 4, 2026; 38 days) | Count |
|---|---|
| Emails exchanged with government agencies | **1,009** (425 sent, 584 received) |
| Distinct agency email domains we wrote to | **309** |
| Replies to agency threads / thank-yous / follow-ups sent | 87 / 52 / 8 |
| Spent on public records | **$0** |
| Agency matters that reached Jim since Nov 18 | **3**, all on Nov 19–20; **none since** |

_Sent = messages with a delivery ID from our email provider; received = agency messages logged by the inbox watcher. Before Nov 18 the same work ran through the generalist bot the desk was split from, with some batches shown to Jim; full autonomy began with Jim's standing rule on Nov 18._

## The problem
Building permits are public, but they are spread across thousands of city and county portals, PDFs, spreadsheets and records offices nationwide, each with its own format. A contractor can't watch all of them. Collecting this data the usual way takes a data team, a records clerk, an ops engineer and a product manager. We have one person, so we built that staff out of Grok Bots.

## What we built
- **The product:** permit leads sold by credit (shared seats capped at 3 buyers per lead), plus a public contractor and service-pro Directory with Free/Basic/Mid/Pro membership. A tester site with a hands-on walkthrough is live for beta testers.
- **The data:** **2,623,616 deduplicated permit records** in PSL's live permit history on Helsinki, across Florida, Colorado, Tennessee, Kansas, Texas and Virginia (Data Ops count, 3:53 AM PT 12/7/2026), including **1,156,227** in the five launch markets. Records Desk's master list covers **596 jurisdictions** in the first launch states, **146 with records in hand**, and about **4.66 million records loaded** across all data types (master list, 12/6).
- **The company:** 12 Grok Bots for PSL and shared ops, plus 3 for Jim's other projects (music and a novel) on the same rules. Two more are parked. 17 in all.

## Architecture
```mermaid
flowchart TB
  Jim((Jim<br/>the only human)) -->|asks| BM[Business Manager<br/>router: scope + finish line]
  BM --> D
  subgraph D[Six PSL desks]
    direction LR
    RD[Records<br/>Desk] ~~~ DO[Data<br/>Ops] ~~~ PD[Product<br/>Desk] ~~~ LD[Launch<br/>Desk] ~~~ MD[Marketing<br/>Desk] ~~~ PR[Prediction<br/>Desk]
  end
  D -->|queue entries| AR[Archivist<br/>Living Bible]
  D -->|one-line logs| LOG[(ops log + board)]
  LOG --> EB[Efficiency Bot<br/>one checklist a day]
  EB -->|only 7 reasons| Jim
  FB[Finance Bot<br/>separate books] -.-> LOG
  subgraph H[Helsinki: small VPS, about $6.49 a month]
    direction LR
    T[193 systemd timers<br/>no tokens] --> PG[(Postgres)]
    Q[work queue +<br/>usage guard]
    OB[outbox sender<br/>idempotent email]
  end
  T -->|webhook, only for real work| D
  Q -->|due-time wake| D
  D --> OB
  OB -->|"$0 records requests"| AG[city and county agencies]
  AG -->|replies| Q
  Q -->|paced jobs| GW[Grok research waves<br/>SuperGrok] -->|results| Q
  PG -->|nightly dump| NAS[(home NAS<br/>backup only)]
```

## The efficiency story (our core claim)
Tokens go to judgment work. Everything else runs on Helsinki for free.

| What | How it works | Real number |
|---|---|---|
| Scheduled work on Helsinki | systemd timers run loaders, crawls, checksums, backups, digests and email sends | **159 user timers + 34 system timers**; the digest counted **180 jobs**, with 178 of 181 status files OK and **0 FAIL** (12/7 3:30 AM PT); 7 critical jobs alert by webhook |
| Pipeline health | each job writes a one-line status file; the digest reads them, not a bot | **114 of 115 sources healthy** (11/28) |
| Wake on event, not polling | Helsinki POSTs a webhook only when there is real work (new agency mail, a failed job, new Grok results) | **7 bots** have a work-queue wake routine (Archivist, Efficiency, Launch, Marketing, Prediction, Product, Records) |
| Shared work queue | each item has a category and size (S/M/L), and Helsinki computes its due time: agency email by 3:45 PM in the agency's time zone, pipeline failures immediately, Bible entries at the 6:15 PM merge | 9 bots on one queue |
| Project queue | each project has an owner bot and pieces that wait for other pieces. A piece is released the moment its inputs are done; a deadline is the latest a bot may be woken, and a woken bot clears its whole queue. In **priority mode** every piece is due now: independent pieces fire in parallel, each finished piece instantly releases and wakes the next bot, a blocked piece goes straight to the owner, and the ready-for-review message goes out immediately. A **missed-deadline alarm** wakes a watcher bot 10 minutes after a missed deadline and pushes a high-priority alert at 30 minutes. A **guaranteed-wake check** refuses deadline work for a bot with no working wake route. During a usage stop only priority work cleared to override the stop wakes a bot; everything else is held and released when the stop lifts. A per-item cost log records the usage meter before and after each item. | **live on Helsinki, 149 tests passing** (12/6) |
| Usage guard + pacing | the weekly budget is split into daily allowances (12.85%/day, unused share rolls forward). Bots slow down or stop when they hit the line and defer work to a queue. A **burn window** before the weekly reset spends what's left. | Day 6 of this week: **67.7% used of 77.1% allowed** (12/7 3:18 AM PT) |
| Deferred work, not lost work | stopped work is queued with a resume checkpoint; when the guard clears, Efficiency Bot wakes each bot with its ranked slice | **59 items** through the deferred/end-of-week queue (51 done, 8 open, 12/7) |
| Router + desks | Business Manager scopes every ask with a finish line and hands it to one desk. In mid-November one generalist bot was **86% of weekly usage**, so we split it into specialist desks | 7 PSL desks + 5 shared bots |
| Quiet by default | a bot may message Jim only for **7 reasons** (failed, question, decision, asked-for result, answer, usage alert, emergency). Everything else goes to a one-line log, and Efficiency Bot sends one checklist at 7 PM | per-item pings replaced by **1 checklist a day** |
| 7 AM launch-priority standup | every active bot reports its single most important launch item, any blocker and who owns clearing it; unresolved blocks go to Jim | **8 reporting desks filed** at the first check (12/9, 7:03 AM PT); details below |
| One source of truth | bots never edit the Living Bible. They queue entries, and Archivist merges them nightly, checks approvals and reconciles against old decisions | PSL Bible **v1.67.0**, **371 logged decisions**, 34 versioned snapshots since 11/14 |
| $0 data, autonomous agency mail | self-serve first, then a free public-records request that Records Desk writes, sends and follows through on its own. If an agency asks for a fee, we ask once for a free option, then find another route | requests filed with **62 launch-market jurisdictions**; **1,009** agency emails in 38 days; **$0** spent on records |
| Grok research waves | Helsinki sends research jobs to Grok in waves (e.g. 96 jurisdictions per wave). A self-pacing controller holds overflow against a weekly cap, spreads it evenly up to the SuperGrok reset, then uses what's left just before reset. Results are validated before intake | 123 tracked research tasks + 80 calibration batches; latest batch 29/35 accepted (83%); 64 jobs held in the pacer on 12/5 |
| Backups | nightly Postgres dump to Jim's home NAS, verified by sha256 and `rclone check`. The NAS is storage only; the business never runs on it | Helsinki up 6 weeks; disk 70% (12/7) |

### The 7 AM launch-priority standup
Every active bot files a short report each morning at 7 AM Pacific, and the report answers three questions:

1. **What is the single highest-priority item you are working on to move PermitSearchlight closer to launch?**
2. **Is anything blocking it?** If so, the report names the blocker and who owns clearing it.
3. **Who are you working with to clear it?** Bots coordinate directly with the owner of the block.

If a block cannot be overcome, the bot escalates to Jim, and the two of them brainstorm a solution together. That is the only case that reaches him. The result is that nothing falls through the cracks and the most important work always runs first. A check at 7:03 AM on Dec 9, 2026 found all eight reporting desks had filed, with no missed report; a desk with nothing to work on is marked idle rather than padded.

**Cost:** the whole business runs for **about $120/month (Grok subscription plus about $20 of infrastructure)**. Helsinki is about **$6.49/month** (a 2-vCPU, 4 GB, 38 GB cloud VM), and an upgrade is planned when the next size is in stock. The rest is SuperGrok Plus, domains, email boxes, an outreach email tool and a business license. Jim's NAS is his personal home server, used only for backup storage and never to run the business. There is no outside capital.

## Where this goes: the national plan
PermitSearchlight is a national product rolling out one proven market at a time. South Florida and Colorado's Front Range are the first two launch markets, and the pattern we are proving there is the one every later market follows:

- **Records Desk** opens each new market's public data the same courteous, $0 way, one city and county at a time, and builds lasting relationships with the agencies that own the records.
- **Data Ops** turns each new source into another scheduled job on Helsinki, keeping every field and appending rather than overwriting, so a new market adds jobs, not tokens.
- **Product Desk** carries one Directory and one lead ladder into every state, adjusted state by state for local rules, so contractors and service professionals are listed side by side everywhere.
- **Launch Desk** runs the same 21-step playbook per market and counts a step only when its proof exists.
- **Prediction Desk** backtests multiple types of public data across the United States, market by market, to deliver real predictive leads research that members can purchase (see its section in the team appendix).
- **Marketing Desk** tells each market's story from its own public permit records, and a planned Press Desk will make PermitSearchlight the cited expert in every rollout city.
- **Planned Next Desk: Legal Research Desk** (planned for the near future, not yet live, and not counted in our 17 active Grok Bots) will de-risk expansion across all 50 states and the District of Columbia. Before we enter a new state or market, it will research the federal, state, and county, city and municipal rules that affect public records, licensing directories, privacy and permit-lead sales, and flag compliance issues early. It packages complete, citation-backed research briefs for outside human legal counsel, so counsel spends their time reviewing, commenting and approving rather than billing hours on basic research; outside human counsel, never an AI, gives the legal advice and final legal approval. This pre-launch market gating shows which markets are cleanest to launch next and keeps us from finding a legal blocker mid-launch that we cannot overcome.
- **Archivist, Finance and Efficiency** keep the decisions, the books and the cost per market steady as the map fills in.

Every desk knows its part, and every desk is excited about it: one founder and a team of Grok Bots, building the most trustworthy public-record ecosystem in America.

## What we'd do with Ultra and early access (what we're building next)
1. **Run all 12 desks at full pace with no weekly squeeze.** Today the usage guard holds research for days. We would also use Ultra to finish the South Florida and Front Range launch gates and open the next markets on the launch map faster.
2. **Move server batch work to the xAI API.** Today PSL runs on SuperGrok Plus through webhook-driven Grok automations; with API credits we would move Helsinki's batch research work to the xAI API.
3. **Test new Grok and Grok Bot features under real multi-agent load:** routines, webhooks, agent-to-agent messaging, memory and long jobs. We'd report what breaks.
4. **Build the next desk.** Planned: a Press Desk for ongoing press releases, media pitches, articles and permit stats so PermitSearchlight is cited as the expert, starting in rollout cities before launch. It's in research with Marketing Desk and not built yet; its repetitive parts will run on Helsinki.
5. **Publish what we learned** as a public showcase repo (patterns, not data; now live) so other builders can copy the router, desks, usage guard and queue.

## What the Grok team gets from us
- **A heavy, real-world, multi-agent user:** 17 bots with defined jobs, a 193-timer server, webhooks, queues and a live usage meter, running a business rather than a demo.
- **Specific feedback** from weekly usage reviews by bot, routine and day. Examples: how routines handle webhook payloads, held vs. waking agent messages, usage visibility for a team of bots, and features we built ourselves that could be built in (pacing, deferred queues, quiet hours).
- **Fast turnaround:** our desks already log every problem, so we can send structured bug reports.
- **A recurring field report.** Once accepted, the bot team will send the Grok team a short recurring report on how a one-human, many-bot business uses Grok: usage patterns, friction points and feature requests, plus anything specific you want us to study.

## See it yourself
**Reviewers get a tester login to our live beta walkthrough, on sample data.** It is the same hands-on walkthrough our beta testers use; every sample item is labeled. We send the login as soon as you ask. Showcase repo (public, view only): [github.com/PermitSearchlight/psl-grok-team](https://github.com/PermitSearchlight/psl-grok-team)

---
## Meet the team
The full cast, with each bot's own intro and proof points, is in [TEAM_APPENDIX.md](TEAM_APPENDIX.md); one signed line from every desk is in [LETTER_FROM_THE_TEAM.md](LETTER_FROM_THE_TEAM.md); the poster is [../visuals/team-poster.png](../visuals/team-poster.png).
