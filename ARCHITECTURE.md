# Architecture

## Roles
- **Human (Jim):** the only person. Sets direction, makes decisions, approves anything that spends money or
  sends something outside the company.
- **Router bot:** scopes every ask with a finish line and hands it to exactly one desk.
- **Desks:** Records, Data Ops, Product, Launch, Marketing, Prediction. Each has one job and explicit
  "anti-jobs" (things it must not do).
- **Archivist:** the only writer of the shared decision document. Desks queue entries; the Archivist merges
  them nightly, checks approvals and reconciles against earlier decisions.
- **Efficiency bot:** reviews usage weekly, sends one checklist a day, and wakes deferred work when the usage guard clears.
- **Finance bot:** separate books, with the math done in scripts.

## The ops server
One small VPS runs systemd **user** timers. Rules that keep it cheap and safe:
1. A job that can be a script is a script. Bots are for judgment.
2. Every job writes a one-line status file (`patterns/status_file`).
3. A digest script reads the status files (`patterns/digest`); a bot reads the digest only when it says there is a problem.
4. A webhook wakes a routine only when there is real work (`patterns/webhook_gate`).
5. Loads follow: dump first (copied to backup storage and checksum-verified), load, verify counts, commit locally, keep an undo script.
6. Disk stays under a fixed ceiling; a guard script stops heavy jobs above it.

## Flow of a Grok research job
```mermaid
sequenceDiagram
  participant C as grok_controller (timer)
  participant W as webhook_post (30 s timer)
  participant G as Grok automation
  participant I as intake + validation
  C->>C: estimate meter, check kill switch and caps
  C->>W: held/ -> requests/ (one job)
  W->>G: one webhook POST per job
  G->>G: research with Grok's own tools
  G->>I: second webhook delivers the result file
  I->>C: result counted; controller re-anchors on real meter readings
```

## Queues
- **workq** (`patterns/workq`): category + size -> due time. Bots do not guess times.
- **wip_queue** (`patterns/wip_queue`): work stopped by the usage guard is recorded with a resume checkpoint and
  ranked (blockers and human decisions first). When the guard clears, each bot is woken with its ranked slice.
- **project_queue** (`patterns/project_queue`, [docs](docs/project-queue.md)): an owner, pieces and waits-for. A deadline is
  the latest wake, a woken bot clears its whole queue, priority mode cascades instantly, and a missed deadline raises an alarm.
- **Decision document queue:** desks append entries; one nightly merge applies them.

## Usage guard
See `patterns/usage_guard`. The weekly budget is split into daily allowances (12.85% per day), unused share rolls
forward, and the final night before the weekly reset is a "burn window" that spends what is left.
