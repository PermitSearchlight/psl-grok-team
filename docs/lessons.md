# What we got wrong, and the fixes

| Mistake | Fix |
|---|---|
| One generalist bot did everything and used **86% of the weekly budget** | A router that scopes each ask with a finish line, plus specialist desks with explicit anti-jobs |
| The digest kept raising false alarms (a nightly job looked "late" after 25 hours) | Stale only after **1.5 x the job's own interval**; unknown cadence is never stale; quiet states (DONE, IDLE, WAITING, RETIRED) are not problems |
| Slow-downs and full stops every day, and bots spent tokens deciding what to do about them | One state file every bot reads first, and a deferred queue with resume checkpoints so stopped work is not lost |
| Several overlapping pacing scripts and overrides for research jobs | One controller with one state file as the single source of truth, plus a kill switch |
| Unneeded chat messages piled up | The 7-reason allowlist (`messaging-allowlist.md`) |
| Bots editing the same shared document | One writer (the Archivist); everyone else queues entries |
| Jobs that "succeeded" but loaded nothing | Loads verify counts and keep an undo script |
| A priority job missed its deadline by hours: the next bot was told to "do it later" and nothing woke it | Deadline = the latest wake, never the earliest work; a woken bot clears its whole queue; priority cascades instantly; a missed-deadline alarm (`docs/project-queue.md`) |
