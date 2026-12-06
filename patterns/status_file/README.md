# Status-file pattern

Every scheduled job ends by writing **one line** to its own file:

```
STATE <UTC timestamp> <job-name> <short detail>
OK 2030-01-08T12:00:00Z nightly-backup dump verified size_mb=412
FAIL 2030-01-08T12:15:02Z example-load 3 of 40 pages returned HTTP 500
```

* `STATE` is `OK`, `FAIL`, or a quiet state (`DONE`, `IDLE`, `WAITING`, `RETIRED`).
* The file is replaced atomically (`write_status.sh`), so a reader never sees half a line.
* A job that crashes before reporting simply goes stale, and the digest notices (`../digest`).
* No bot reads these files. The digest script does, and a bot is woken only when the digest shows a problem.

Use: `STATUS_DIR=./status ./write_status.sh OK my-job "loaded 120 rows"`. See `example_job.sh` for a wrapped job.
