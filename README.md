# PermitSearchlight x Grok: one human, 17 Grok Bots, one small server

<p align="center"><img src="visuals/team-poster.png" alt="Operation: Permit Searchlight, the team poster" width="420"></p>

[![tests](https://github.com/PermitSearchlight/psl-grok-team/actions/workflows/tests.yml/badge.svg)](https://github.com/PermitSearchlight/psl-grok-team/actions/workflows/tests.yml)

**PermitSearchlight (PSL)** turns public building-permit records into leads for contractors and service pros, and runs a free public Directory of licensed contractors and handymen. It is pre-launch, rolling out in stages across the U.S., starting with South Florida and Colorado's Front Range, and beta testers are using it now.

**It was built with Grok. The bots wrote the code. Jim Helton made the decisions.** Jim is the only human. He designs the systems and approves anything that costs money or goes outside the company; a team of Grok Bots does the rest: a router that scopes every ask, specialist desks that do the work, and one small server (we call it **Helsinki**) that does every repeatable job without spending a token.

## Our mission and five pillars

> **Mission.** Build the most trustworthy public-record ecosystem in America—where data providers are respected, the public gets transparent truth, and contractors and service professionals earn real opportunities.

These five pillars define who we are, how every bot and every human on this team works, and the product we deliver. They work together as one foundation.

**1. Integrity Above All Else.** Integrity drives everything we do—not just when it's easy, but especially when it's difficult. The true test of integrity comes when making the most difficult decisions. There should never be a question or a dilemma as to what the right path is.

**2. Respect for the Individual.** Respect begins at home, with every person and persona inside the company, and extends to our data providers, our members and the public. Each has their own goals and purpose. Never lose sight of the person on the other end: treat everyone as they wish to be treated, and approach every solution as if the need were your own.

**3. Relentless Pursuit of Perfection.** Perfection is never truly obtainable, so we never accept the status quo. Good enough never is. We celebrate breakthroughs today, then get back to work tomorrow to outgrow them. 99% finished is 100% not done. Every failure teaches what does not work and moves us closer to what works better. Different is not always better, but better is always different: don't just embrace change, be the change.

**4. Deliver Real, Meaningful Solutions That Promote Mutual Success.** We build an ecosystem where everyone's success reinforces everyone else's. Supporting our data sources strengthens our relationships and infrastructure; serving the public without compromising their privacy or experience earns their trust first; and that trust delivers higher-converting, truly meaningful opportunities to our members. When everybody wins, everybody wins.

**5. Let the Data Tell the Story.** No Yelp games, no cherry-picking, no chasing a preferred answer. Disclose the math, keep every record, study what doesn't hold up as closely as what does, and connect the dots honestly.

## The 7 AM launch-priority standup
Every active bot files a short report at 7 AM Pacific: the single most important item it is working on to bring PermitSearchlight closer to launch, anything blocking it, and who owns clearing that block. Bots work directly with the block's owner, and only a block that cannot be overcome reaches Jim, so the two can brainstorm a solution. Nothing falls through the cracks, and the most important work always runs first. A check at 7:03 AM on Dec 9, 2026 found all eight reporting desks had filed.

## By the numbers
| What | Number | Read on |
|---|---|---|
| Emails with government agencies, handled by Records Desk on its own | **1,009** (425 sent, 584 received) in 38 days, Oct 28 to Dec 4, 2026 | 12/5 |
| Spent on public records | **$0** | 12/5 |
| Deduplicated permit records in PSL's live history | **2,623,616** across Florida, Colorado, Tennessee, Kansas, Texas and Virginia | 12/7 |
| Scheduled jobs on Helsinki | **159 user timers + 34 system timers**; 180 jobs counted, 178 of 181 status files OK, 0 FAIL | 12/7 |
| Grok Bots | **17** (12 for PSL and shared ops, 3 for Jim's other projects, 2 parked) | 12/7 |
| One generalist bot at its worst | **86%** of weekly usage, which is why the router and desks exist | 11/18 |
| Running cost | about **$120/month** (Grok subscription plus about $20 of infrastructure); Helsinki about $6.49/month | 12/6 |

Where each number comes from: [docs/PROOF.md](docs/PROOF.md).

## How it is wired
<p align="center"><img src="visuals/architecture.png" alt="Architecture: one human, a router, six desks, one small server" width="900"></p>

Tokens are for judgment. Everything else runs as a plain script on a small server: scheduled loads, crawls, backups, health checks and digests. Each script writes a **one-line status file**; a **digest script** reads those files, so no bot has to. A bot is woken, through a **webhook or a work queue**, only when a status says something needs a decision. A **usage guard** splits the weekly Grok budget into daily allowances, a **deferred queue** keeps paused work from being lost, and a **project queue** turns a multi-part job into a cascade that finishes as fast as the pieces allow ([how it works](docs/project-queue.md)). Research jobs are **paced by a controller script** and handed to Grok automations by webhook.

### How we use Grok (and how we do not)
We are heavy users of **Grok Bot and Grok automations on a flat-rate subscription**, not of a per-token API.
The server makes **no direct model-API calls** and holds **no model-API key**. Instead:

1. A script (`patterns/grok_controller`) decides when each research job may go out, based on a usage meter,
   a kill switch, and daily and weekly caps.
2. A watcher (`patterns/webhook_gate/webhook_post.py`, a 30-second timer) writes each released job as a file and
   sends **one webhook POST per job** to a Grok automation (a Grok scheduled task).
3. Grok does the research with its own tools and writes a result file back; a **second webhook** delivers each
   result to PSL's intake, where it is validated before it is used.

If we were given API credits we would move this to the API; today everything runs through the subscription.


## The team
Thirteen characters, one searchlight: Jim and twelve bots. Full gallery in [CAST.md](CAST.md); each bot's own introduction is in [docs/TEAM_APPENDIX.md](docs/TEAM_APPENDIX.md); one signed line from every desk is in [docs/LETTER_FROM_THE_TEAM.md](docs/LETTER_FROM_THE_TEAM.md).

<p><a href="CAST.md"><img src="visuals/cast/01-jim-helton.png" width="64" title="The Founder: Jim Helton"></a> <a href="CAST.md"><img src="visuals/cast/02-business-manager.png" width="64" title="The Harbor Master: Business Manager"></a> <a href="CAST.md"><img src="visuals/cast/03-launch-desk.jpg" width="64" title="The Flight Director: Launch Desk"></a> <a href="CAST.md"><img src="visuals/cast/04-records-desk.png" width="64" title="The Envoy: Records Desk"></a> <a href="CAST.md"><img src="visuals/cast/05-data-ops.png" width="64" title="The Systems Guru: Data Ops"></a> <a href="CAST.md"><img src="visuals/cast/06-prediction-desk.png" width="64" title="The Oracle: Prediction Desk"></a> <a href="CAST.md"><img src="visuals/cast/07-archivist.png" width="64" title="The Keeper: Archivist Bot"></a> <a href="CAST.md"><img src="visuals/cast/08-product-desk.png" width="64" title="The Architect: Product Desk"></a> <a href="CAST.md"><img src="visuals/cast/09-marketing-desk.png" width="64" title="The Storyteller: Marketing Desk"></a> <a href="CAST.md"><img src="visuals/cast/10-finance-bot.png" width="64" title="The Ledger Keeper: Finance Bot"></a> <a href="CAST.md"><img src="visuals/cast/11-efficiency-bot.png" width="64" title="The Fixer: Efficiency Bot"></a> <a href="CAST.md"><img src="visuals/cast/12-dr-eggbot.png" width="64" title="The Bot Maker: Dr. Eggbot"></a> <a href="CAST.md"><img src="visuals/cast/13-orchestrator.png" width="64" title="The Maestro: Orchestrator Bot"></a> </p>

## Read more
| Document | What it is |
|---|---|
| [docs/PITCH.md](docs/PITCH.md) | The full pitch: the problem, what we built, the efficiency story, what we would do with Grok access |
| [docs/TEAM_APPENDIX.md](docs/TEAM_APPENDIX.md) | Each bot introduces itself, with proof points |
| [docs/LETTER_FROM_THE_TEAM.md](docs/LETTER_FROM_THE_TEAM.md) | One sentence from each desk, in its own voice |
| [docs/DAY_IN_THE_LIFE.md](docs/DAY_IN_THE_LIFE.md) | A real day from our ops log, hour by hour |
| [docs/PROOF.md](docs/PROOF.md) | Where each number comes from and how to verify it |
| [docs/lessons.md](docs/lessons.md) | What we got wrong and the fixes |

## What is in the repo
| Path | What it shows |
|---|---|
| `patterns/status_file/` | The status-file pattern: every job leaves a one-line, atomically written status |
| `patterns/digest/` | Digest script: reads status files, flags only real problems. **Stale limit = 1.5 x the job's own interval** (the fix for a digest that kept raising false alarms) |
| `patterns/grok_controller/` | Zero-token pacer: meter estimate, even curve, end-of-week burn, kill switch |
| `patterns/webhook_gate/` | "POST only when there is real work": the watcher and a dispatch gate |
| `patterns/usage_guard/` | Daily allowances with rollover, caution/cease states, and a final-night burn window |
| `patterns/wip_queue/` | Deferred and end-of-week queue with ranking, so paused work is never lost |
| `patterns/workq/` | Category + size -> due-time scheduler (bots tag; a script computes the time) |
| `patterns/project_queue/` | **Project queue:** owner, pieces, waits-for, priority cascade, guard rules, missed-deadline alarm, per-item cost log. Explained in [`docs/project-queue.md`](docs/project-queue.md) |
| `systemd/` | Example `.service` / `.timer` units using generic names |
| `examples/` | Fake sample status files and a sample digest |
| `docs/` | [How the project queue works](docs/project-queue.md); the 7-reason messaging allowlist; lessons learned |

The Python patterns have unit tests (`python3 -m unittest` inside each folder) and use only the standard library.

This repository is a **showcase of the patterns**, not the product: sanitized, generic copies of the small scripts that keep a team of AI bots fast, quiet and inside a flat-rate usage budget. There is no data, no host, no credential and no customer in here. Every secret is an environment variable; see [SECURITY.md](SECURITY.md).

## What we would do next
Also planned for the near future: a Legal Research Desk (not yet live, and not counted among our 17 active Grok Bots) to research federal, state and local rules across all 50 states and DC and prepare citation-backed briefs for outside human legal counsel before we enter each new market.

Run every desk at full pace without a weekly squeeze; move server batch work to the xAI API if given credits; test new Grok and Grok Bot features under real multi-agent load (routines, webhooks, agent-to-agent messaging, memory, long jobs) and report what breaks; and keep publishing what we learn so other builders can copy the router, the desks, the usage guard and the queue.

## About
Built by [Jim Helton](https://github.com/Loqutis) for [PermitSearchlight](https://permitsearchlight.com), pre-launch. Reviewers: a tester login to our live beta walkthrough, on sample data, is available on request.

## License
All rights reserved. This repository is published for viewing only; see [LICENSE](LICENSE).
