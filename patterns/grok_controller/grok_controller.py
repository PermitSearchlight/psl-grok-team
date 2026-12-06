#!/usr/bin/env python3
"""Grok controller: a zero-token pacer that decides WHEN each queued research job goes out.

Why: our research jobs run on a flat-rate Grok subscription whose usage meter resets weekly. We want the
meter to land near 100% just before the reset, never run dry in the middle of the week, and stay
quiet when nothing is queued. A script does the pacing; no bot turn is spent on it.

How a job moves (plain files, one JSON per job):
    held/  ->  requests/  ->  (webhook POST to the Grok automation, see ../webhook_gate)  ->  inflight/
           ->  results/   (written by the automation, delivered back by a second webhook)

This script only does the held -> requests step, at the right moments. The watcher sends the webhook.
No direct model-API calls anywhere: Grok does the research inside its own scheduled-task runtime.

Pacing
  * meter estimate = last real reading + (jobs released since) x learned percent-per-job
  * phase 1 (curve): spread jobs evenly so the meter reaches (target - reserve)% at the burn start
  * phase 2 (burn): from `burn_lead_min` before the reset, release at a short fixed gap up to burn_target
  * kill switch: a file named PAUSE in held/ always wins; so does a full disk
Commands
  tick                run every few minutes from a timer
  meter PCT           record a real meter reading (a human or another script records a real reading)
  status              print the one-line status
Config via env: GC_BASE (job folders, default ./jobs), GC_RESET_WEEKDAY (0=Mon), GC_RESET_HHMM, GC_TZ
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import shutil
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(os.environ.get("GC_BASE", "jobs"))
TZ = ZoneInfo(os.environ.get("GC_TZ", "America/Los_Angeles"))
UTC = dt.timezone.utc
STATE_P = BASE / "controller_state.json"
STATUS_P = Path(os.environ.get("GC_STATUS", str(BASE / "grok-controller.status")))
CFG = {
    "reset_weekday": int(os.environ.get("GC_RESET_WEEKDAY", "0")),
    "reset_hhmm": os.environ.get("GC_RESET_HHMM", "12:00"),
    "target_pct": 100.0, "reserve_pct": 5.0,       # curve aims at target - reserve until the burn starts
    "burn_lead_min": 98, "burn_target_pct": 105.0,  # then burn the reserve ASAP
    "stop_before_reset_min": 5, "min_gap_min": 5, "burn_gap_min": 3,
    "max_outstanding": 3, "disk_stop_pct": 80, "default_pct_per_job": 0.5,
}


def now() -> dt.datetime:
    return dt.datetime.now(UTC)


def week_bounds(t: dt.datetime) -> tuple[dt.datetime, dt.datetime]:
    hh, mm = map(int, CFG["reset_hhmm"].split(":"))
    loc = t.astimezone(TZ)
    d = loc.date() - dt.timedelta(days=(loc.weekday() - CFG["reset_weekday"]) % 7)
    start = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=TZ)
    if start > loc:
        start -= dt.timedelta(days=7)
    return start.astimezone(UTC), (start + dt.timedelta(days=7)).astimezone(UTC)


def load_state() -> dict:
    try:
        return json.loads(STATE_P.read_text())
    except Exception:
        return {"week_start": None, "released": [], "meter": {"pct": 0.0, "tasks_at": 0, "rate": CFG["default_pct_per_job"]}}


def save_state(st: dict) -> None:
    STATE_P.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_P.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=1, sort_keys=True))
    os.replace(tmp, STATE_P)


def meter_est(st: dict) -> float:
    m = st["meter"]
    return min(110.0, m["pct"] + max(0, len(st["released"]) - m["tasks_at"]) * m["rate"])


def record_meter(st: dict, pct: float) -> None:
    """A real reading arrives: learn the percent-per-job rate (moving average) and re-anchor."""
    m, n = st["meter"], len(st["released"])
    if n - m["tasks_at"] >= 5 and pct > m["pct"]:
        m["rate"] = round(0.5 * m["rate"] + 0.5 * (pct - m["pct"]) / (n - m["tasks_at"]), 4)
    elif n >= 10 and pct > 0:
        m["rate"] = round(0.5 * m["rate"] + 0.5 * pct / n, 4)
    m["rate"] = max(0.05, min(5.0, m["rate"]))
    m["pct"], m["tasks_at"] = pct, n


def tasks_until(st: dict, pct: float) -> int:
    """How many total releases this week would put the meter at `pct`."""
    m = st["meter"]
    return int(m["tasks_at"] + math.floor((pct - m["pct"]) / m["rate"] + 1e-9))


def held_files() -> list[Path]:
    d = BASE / "held"
    return sorted(f for f in d.glob("*.json") if not f.name.startswith(".")) if d.is_dir() else []


def outstanding() -> int:
    return sum(len(list((BASE / d).glob("*.json"))) for d in ("requests", "inflight") if (BASE / d).is_dir())


def disk_pct() -> int:
    s = os.statvfs(BASE if BASE.exists() else ".")
    return int(100 * (s.f_blocks - s.f_bfree) / s.f_blocks)


def due_gap_min(st: dict, t: dt.datetime) -> float | None:
    """Minutes to wait between releases right now; None means 'do not release'."""
    _, reset = week_bounds(t)
    burn_start = reset - dt.timedelta(minutes=CFG["burn_lead_min"])
    stop = reset - dt.timedelta(minutes=CFG["stop_before_reset_min"])
    n = len(st["released"])
    if t >= stop:
        return None
    if t >= burn_start:                                   # phase 2: burn
        return CFG["burn_gap_min"] if n < tasks_until(st, CFG["burn_target_pct"]) else None
    cap = tasks_until(st, CFG["target_pct"] - CFG["reserve_pct"])
    if n >= cap:                                          # phase 1 budget is spent
        return None
    left_min = (burn_start - t).total_seconds() / 60
    return max(CFG["min_gap_min"], left_min / max(1, cap - n))


def tick(t: dt.datetime | None = None) -> str:
    t = t or now()
    st = load_state()
    ws, _ = week_bounds(t)
    if st["week_start"] != ws.isoformat():                # weekly reset: counts clear, meter restarts at 0
        st.update(week_start=ws.isoformat(), released=[])
        st["meter"].update(pct=0.0, tasks_at=0)
    verdict = "idle"
    if (BASE / "held" / "PAUSE").exists():
        verdict = "paused"
    elif disk_pct() >= CFG["disk_stop_pct"]:
        verdict = "disk-stop"
    elif not held_files():
        verdict = "nothing-held"
    elif outstanding() >= CFG["max_outstanding"]:
        verdict = "max-outstanding"
    else:
        gap = due_gap_min(st, t)
        last = dt.datetime.fromisoformat(st["released"][-1]) if st["released"] else None
        if gap is None:
            verdict = "capped"
        elif last is None or (t - last).total_seconds() / 60 >= gap:
            f = held_files()[0]
            (BASE / "requests").mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(BASE / "requests" / f.name))
            st["released"].append(t.isoformat())
            verdict = f"released {f.name}"
    save_state(st)
    line = (f"OK {t.strftime('%Y-%m-%dT%H:%M:%SZ')} grok-controller {verdict} est_meter={meter_est(st):.1f}% "
            f"released_week={len(st['released'])} held={len(held_files())} outstanding={outstanding()}")
    STATUS_P.parent.mkdir(parents=True, exist_ok=True)
    STATUS_P.write_text(line + "\n")
    return line


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "status"
    if cmd == "tick":
        print(tick())
    elif cmd == "meter":
        st = load_state()
        record_meter(st, float(argv[1]))
        save_state(st)
        print(f"meter={st['meter']}")
    else:
        print(STATUS_P.read_text().strip() if STATUS_P.exists() else "no status yet")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
