# psl-grok-team: one human, 17 Grok Bots, one small server

[![tests](https://github.com/PermitSearchlight/psl-grok-team/actions/workflows/tests.yml/badge.svg)](https://github.com/PermitSearchlight/psl-grok-team/actions/workflows/tests.yml)

**PermitSearchlight (PSL)** turns public building-permit records into leads for contractors and service pros,
and runs a free public Directory of licensed contractors and handymen. It is pre-launch (starting in a small number of U.S.
states) and has beta testers using it now.

**It was built with Grok. The bots wrote the code. Jim made the decisions.** Jim is the only human. He does
not write code; he sets direction, approves anything that costs money or goes outside the company, and the
Grok Bot team does the rest: a router that scopes every ask, specialist desks that do the work, and one
small server that does every repeatable job without spending a token.

This repository is a **showcase of the patterns**, not the product: sanitized, generic copies of the small
scripts that keep a team of AI bots fast, quiet and inside a flat-rate usage budget. There is no data, no
host, no credential and no customer in here. Every secret is an environment variable; see `SECURITY.md`.

## The idea in one paragraph
Tokens are for judgment. Everything else runs as a plain script on a small server (under $10/month): scheduled
loads, crawls, backups, health checks and digests. Each script writes a **one-line status file**; a **digest
script** reads those files, so no bot has to. A bot is woken, through a **webhook or a work queue**, only when a
status says something needs a decision. A **usage guard** splits the weekly Grok budget into daily allowances and
tells every bot when to slow down, and a **deferred queue** keeps paused work from being lost, and a **project queue** turns a multi-part job into a cascade that finishes as fast as the pieces allow ([how it works](docs/project-queue.md)). Research jobs are
**paced by a controller script** and handed to Grok automations by webhook.

## Architecture
```mermaid
flowchart LR
  Human((Jim<br/>the only human)) -->|asks| BM[Router bot<br/>scopes the ask + a finish line]
  BM --> RD[Records desk]
  BM --> DO[Data ops desk]
  BM --> PD[Product desk]
  BM --> LD[Launch desk]
  BM --> MD[Marketing desk]
  BM --> PR[Prediction desk]
  RD & DO & PD & LD & MD & PR -->|queue entries| AR[Archivist<br/>single writer of the decision doc]
  RD & DO & PD & LD & MD & PR -->|one-line done / problem logs| LOG[(ops log + board)]
  LOG --> EB[Efficiency bot<br/>daily checklist, weekly review]
  EB -->|only 7 reasons| Human
  subgraph Server["Ops server (small VPS, systemd timers)"]
    T[systemd timers<br/>scheduled scripts]
    PG[(Postgres)]
    Q[work queue<br/>category, size, due time]
    G[usage guard + Grok controller]
    OB[outbox sender<br/>idempotent email]
  end
  T --> PG
  T -->|status files| DIG[digest script] -->|push notification| Human
  T -->|real work only| WH{{webhook}} -->|wakes routine| DO & RD & AR
  Q -->|due-time wake| BM & RD & DO & AR
  PG -->|nightly dump, checksum-verified| NAS[(Off-server<br/>backup storage)]
  G -->|paced jobs: webhook POST| GA[Grok automations<br/>scheduled tasks on the subscription] -->|result files, second webhook| Q
```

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

## The numbers behind the story
| What | Number |
|---|---|
| One generalist bot at its worst | 86% of weekly usage, which is why the router and desks exist |
| Cost | about $120/month (Grok subscription plus about $20 of infrastructure) |

Everything else in this repo is code you can run: `python3 -m unittest` inside any `patterns/` folder.

## What we would do next
Run every desk at full pace without a weekly squeeze; test new Grok and Grok Bot features under real multi-agent
load (routines, webhooks, agent-to-agent messaging, memory, long jobs) and report what breaks; and open-source
what we learned so other builders can copy the router, the desks, the usage guard and the queue.

## License
All rights reserved. This repository is published for viewing only; see `LICENSE`.
