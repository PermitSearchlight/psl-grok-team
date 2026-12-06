# Digest

`job_digest.py` reads every `*.status` file (see `../status_file`) and writes one tiny report.

* First line starts with `OK` when there are no new problems, so a daily checklist can skip it.
* **Cadence rule (the anti-false-alarm fix):** a job is STALE only when it has missed its own schedule by more than
  1.5 x its interval. Put intervals in `job_cadence.conf` (`nightly-backup 24`, `one-off-load never`). A job with no
  known interval is never flagged stale.
* Quiet states are never problems.
* Optional push: set `NOTIFY_CMD` to a command that reads the message on stdin. At most one push per job per
  `ALERT_REPEAT_H` hours.
* The digest writes its own status file, so something can watch the watcher.

Run: `STATUS_DIR=examples/sample_status CADENCE_CONF=examples/job_cadence.conf python3 job_digest.py`
