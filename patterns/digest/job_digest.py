#!/usr/bin/env python3
"""Status-file digest: one tiny report, zero bot cost.

Reads  $STATUS_DIR/*.status        (one line per job: STATE ISO-UTC job detail)
       $CADENCE_CONF               (optional lines "job-name hours" or "job-name never")
Writes $DIGEST_OUT                 (only real new problems; first line starts "OK" when there are none)
       $STATUS_DIR/job-digest.status (the digest's own status line, so something can watch the digest)

The anti-false-alarm rule: a job is STALE only after it has missed its own schedule by more than
STALE_MULT (1.5) x its interval. A daily job is not "late" at 25 hours, and a job with no known
interval is never flagged stale. Quiet states (DONE, IDLE, WAITING, RETIRED) are never problems.

Optional push: if NOTIFY_CMD is set, it is run once per new problem (message on stdin), and repeated
at most every ALERT_REPEAT_H hours for the same job.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

STATUS_DIR = Path(os.environ.get("STATUS_DIR", "status"))
CADENCE_CONF = Path(os.environ.get("CADENCE_CONF", "job_cadence.conf"))
DIGEST_OUT = Path(os.environ.get("DIGEST_OUT", str(STATUS_DIR / "_digest.txt")))
STATE_PATH = Path(os.environ.get("DIGEST_STATE", str(STATUS_DIR / "_digest_state.json")))
STALE_MULT = float(os.environ.get("STALE_MULT", "1.5"))
ALERT_REPEAT_H = float(os.environ.get("ALERT_REPEAT_H", "6"))
QUIET = {"DONE", "IDLE", "WAITING", "RETIRED"}


def parse_ts(s: str) -> dt.datetime | None:
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def load_cadence(path: Path) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            parts = line.split("#")[0].split()
            if len(parts) == 2:
                out[parts[0]] = None if parts[1] == "never" else float(parts[1])
    return out


def read_status(path: Path) -> dict:
    line = path.read_text(errors="replace").strip().splitlines()[0] if path.stat().st_size else ""
    parts = line.split(None, 3)
    state = parts[0] if parts else "UNKNOWN"
    ts = parse_ts(parts[1]) if len(parts) > 1 else None
    return {"job": path.stem, "state": state, "ts": ts, "detail": parts[3] if len(parts) > 3 else ""}


def classify(rec: dict, cadence: dict, now: dt.datetime) -> str | None:
    """Return a problem description, or None when the job is fine or quiet."""
    if rec["state"] == "FAIL":
        return f"FAIL: {rec['detail'][:160]}"
    if rec["state"] in QUIET:
        return None
    hours = cadence.get(rec["job"])
    if hours is None or rec["ts"] is None:
        return None if rec["state"] == "OK" else f"unreadable status ({rec['state']})"
    age_h = (now - rec["ts"]).total_seconds() / 3600
    if age_h > STALE_MULT * hours:
        return f"STALE: last report {age_h:.1f} h ago, expected every {hours:g} h"
    return None


def notify(message: str) -> None:
    cmd = os.environ.get("NOTIFY_CMD")
    if cmd:
        subprocess.run(shlex.split(cmd), input=message.encode(), capture_output=True, timeout=60)


def run(now: dt.datetime | None = None) -> int:
    now = now or dt.datetime.now(dt.timezone.utc)
    cadence = load_cadence(CADENCE_CONF)
    state = json.loads(STATE_PATH.read_text()) if STATE_PATH.exists() else {}
    jobs, problems, counts = [], [], {}
    for p in sorted(STATUS_DIR.glob("*.status")):
        if p.name.startswith(("_", ".")) or p.stem == "job-digest":
            continue
        rec = read_status(p)
        jobs.append(rec)
        counts[rec["state"]] = counts.get(rec["state"], 0) + 1
        why = classify(rec, cadence, now)
        if why:
            problems.append((rec["job"], why))

    alerted = state.get("alerted", {})
    for job, why in problems:
        last = parse_ts(alerted.get(job, ""))
        if last is None or (now - last).total_seconds() / 3600 >= ALERT_REPEAT_H:
            notify(f"{job}: {why}")
            alerted[job] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    state["alerted"] = {j: t for j, t in alerted.items() if any(j == p[0] for p in problems)}
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=1))

    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    head = "OK" if not problems else f"PROBLEMS={len(problems)}"
    lines = [f"{head} {stamp} {len(jobs)} jobs " + " ".join(f"{k}={v}" for k, v in sorted(counts.items()))]
    lines += [f"- {job}: {why}" for job, why in problems]
    DIGEST_OUT.write_text("\n".join(lines) + "\n")
    (STATUS_DIR / "job-digest.status").write_text(
        f"{'OK' if not problems else 'FAIL'} {stamp} job-digest {len(jobs)} jobs {len(problems)} problems\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(run())
