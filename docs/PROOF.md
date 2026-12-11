# Proof and how to verify it
_Updated 2026-12-10. Every claim in the application can be checked against one of the sources below._

## What a reviewer can look at today
- **The showcase repo:** [github.com/PermitSearchlight/psl-grok-team](https://github.com/PermitSearchlight/psl-grok-team). Generic, runnable patterns (status files, digest, usage guard, work queues, project queue, Grok controller) with unit tests that run in CI, example systemd units and fake sample data. No data, hosts or credentials.
- **The live site:** [permitsearchlight.com](https://permitsearchlight.com) shows a "coming soon" page, because PSL is pre-launch and the product sits behind a login.
- **A tester login:** reviewers get a login to our live beta walkthrough, on sample data, as soon as they ask. The same walkthrough our beta testers use; every sample item is labeled.
- **The team poster and cast:** [../visuals/team-poster.png](../visuals/team-poster.png) and [../visuals/cast/](../visuals/cast/).

## Where each headline number comes from
| Claim | Value | Source | Read on |
|---|---|---|---|
| Emails with government agencies | 1,009 (425 sent, 584 received), Oct 28 to Dec 4, 2026 | Mail ledgers (every sent email has a delivery ID from our email provider) and the inbox watcher's log | 12/5 |
| Distinct agency email domains | 309 | Same ledgers | 12/5 |
| Spent on public records | $0 | Records Desk ledger and Finance Bot's books | 12/5 |
| Deduplicated permit records | 2,623,616 (1,156,227 in the five launch markets) | Data Ops row count of the live permit history on Helsinki | 12/7, 3:53 AM PT |
| Jurisdictions mapped / with records in hand / records loaded | 596 / 146 / about 4.66 million | Records Desk master list | 12/6 |
| Scheduled jobs | 159 user timers + 34 system timers; digest counted 180 jobs, 178 of 181 status files OK, 0 FAIL | The 15-minute job digest | 12/7, 3:30 AM PT |
| Grok Bots | 17 (12 for PSL and shared ops, 3 for Jim's other projects, 2 parked) | Grok Bot usage report by bot, last 30 days (Nov 7 to Dec 7) | 12/7 |
| One generalist bot at its worst | 86% of weekly usage | Usage report by bot, mid-November | 11/18 |
| Living Bible | v1.67.0, 371 logged decisions, 34 versioned snapshots since 11/14 | Archivist Bot's archive | 12/6 |
| Cost | about $120 a month (Grok subscription plus about $20 of infrastructure); Helsinki about $6.49 a month | Finance Bot's books | 12/6 |

## How we use Grok (subscription, not the API)
Helsinki does not call the xAI API directly. It has no xAI API key and makes no per-token API calls. A paced controller decides when each research job goes out; a watcher sends one webhook POST per job to a Grok automation (a Grok scheduled task running on the SuperGrok Plus subscription); Grok does the research with its own tools and writes a result file back; a second webhook delivers each result to PSL's intake, where it is validated. Verifiable counts, Oct 21 to Dec 6, 2026: 832 jobs released by the pacer log (about 130 in the current Grok week), about 1,315 result files and 2,255 acknowledgements in the results archive, 118 failed jobs kept on file. With API credits we would move server batch work to the xAI API.

## Honest scope
- **Pre-launch.** No paying customers yet, so we lead with the operation, not revenue. Beta testers are using the product now.
- **Grok writes the code.** Jim designs the systems, processes and infrastructure; Grok writes the code. Jim studied computer programming with a mathematics minor, coded from age 12 and ran a custom-software business, so the design is his.
- **Ultra is not assumed to be permanent.** We would keep the usage guard in place either way.
- **What stays private:** data, credentials, server addresses, contractor and homeowner records, and anything a customer entered. The showcase repo holds patterns and fake examples only.
