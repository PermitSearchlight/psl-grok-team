#!/usr/bin/env python3
"""Usage guard: daily allowances with rollover, plus a final-night burn window.

The weekly budget of a metered subscription is split into daily allowances.
Unused share rolls forward (the allowance is cumulative). Every bot reads one
small JSON state file before doing optional work.

States
  ok        used < allowance - CAUTION_MARGIN
  caution   allowance - margin <= used < allowance   (slow down: defer heavy work)
  cease     used >= allowance                        (stop optional work until the guard day ends)
            used >= 100                              (stop until the weekly reset)
  prefinal  5h >= hours_left > 4                     (submit work in progress)
  final     hours_left <= 4                          (daily caps off)
  burn      [reset - 3h12m, reset - 1h12m)           (caps off: spend what is left before the reset)

Usage
  usage_guard.py <percent_used> <week_reset_iso_local> [--dry-run] [--now ISO] [--alarm]

Configuration (environment)
  USAGE_GUARD_STATE       path of the JSON state file     (default ./usage_guard_state.json)
  USAGE_GUARD_DAILY_PCT   allowance added per day         (default 12.85 = 90% over 7 days)
  USAGE_GUARD_MARGIN      caution margin in points        (default 3)
  USAGE_GUARD_NOTIFY_CMD  command that reads a message on stdin and pushes it to the human
                          (optional; for example a script that POSTs to a URL held in a secret)
  USAGE_GUARD_WAKE_CMD    command run once when the burn window opens, to wake deferred work (optional)
"""
import datetime as dt
import fcntl
import json
import os
import pathlib
import shlex
import subprocess
import sys

STATE_PATH = pathlib.Path(os.environ.get("USAGE_GUARD_STATE", "usage_guard_state.json"))
DAILY_PCT = float(os.environ.get("USAGE_GUARD_DAILY_PCT", "12.85"))
MARGIN = float(os.environ.get("USAGE_GUARD_MARGIN", "3"))
BURN_LEAD = dt.timedelta(hours=3, minutes=12)
BURN_TAIL = dt.timedelta(hours=1, minutes=12)


def decide(used: float, reset: dt.datetime, now: dt.datetime) -> dict:
    """Pure function: usage + clock -> state. All the policy lives here."""
    start = reset - dt.timedelta(days=7)
    day = max(1, min(7, int((now - start).total_seconds() // 86400) + 1))
    allow = round(day * DAILY_PCT, 2)
    hours_left = (reset - now).total_seconds() / 3600
    burn_start, burn_end = reset - BURN_LEAD, reset - BURN_TAIL
    in_burn = hours_left > 0 and burn_start <= now < burn_end

    if hours_left > 0 and used >= 100:
        state = "cease"
    elif in_burn:
        state = "burn"
    elif 0 < hours_left <= 4:
        state = "final"
    elif 0 < hours_left <= 5:
        state = "prefinal"
    elif used >= allow:
        state = "cease"
    elif used >= allow - MARGIN:
        state = "caution"
    else:
        state = "ok"
    return {
        "state": state, "used_pct": used, "allowance_pct": allow, "guard_day": day,
        "hours_left": round(hours_left, 2), "in_burn": in_burn,
        "burn_window_start": burn_start.isoformat(timespec="minutes"),
        "burn_window_end": burn_end.isoformat(timespec="minutes"),
    }


def banner(rec: dict) -> str:
    allow = rec["allowance_pct"]
    return (f"Current Usage: {rec['used_pct']}% | Today's Slowdown: {allow - MARGIN:.2f}% | "
            f"Today's Full Stop: {allow:.2f}% | Current State: {rec['state']}")


def _atomic_write(path: pathlib.Path, rec: dict) -> None:
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, indent=1))
    os.replace(tmp, path)


def _run_hook(env_name: str, stdin_text: str = "") -> bool:
    cmd = os.environ.get(env_name)
    if not cmd:
        return False
    r = subprocess.run(shlex.split(cmd), input=stdin_text.encode(), capture_output=True, timeout=120)
    return r.returncode == 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    dry = "--dry-run" in argv
    alarm = "--alarm" in argv
    now = dt.datetime.now().replace(microsecond=0)
    if "--now" in argv:
        now = dt.datetime.fromisoformat(argv[argv.index("--now") + 1])
    pos, skip = [], False
    for i, a in enumerate(argv):
        if skip:
            skip = False
        elif a == "--now":
            skip = True
        elif not a.startswith("--"):
            pos.append(a)
    if len(pos) != 2:
        sys.exit(__doc__)
    used, reset = float(pos[0]), dt.datetime.fromisoformat(pos[1])

    with open(str(STATE_PATH) + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        prev = json.loads(STATE_PATH.read_text()) if STATE_PATH.exists() else {}
        rec = decide(used, reset, now)
        reset_iso = reset.isoformat(timespec="minutes")
        rec.update({
            "checked_at": now.isoformat(timespec="minutes"),
            "week_resets": reset_iso,
            "prev_state": prev.get("state"),
            "cease_until": None,
        })
        if rec["state"] == "cease":
            day_end = reset - dt.timedelta(days=7) + dt.timedelta(days=rec["guard_day"])
            rec["cease_until"] = reset_iso if used >= 100 else day_end.isoformat(timespec="minutes")
        if not dry:
            _atomic_write(STATE_PATH, rec)

        # one-time wake of deferred work when the burn window opens
        if rec["state"] == "burn" and prev.get("state") != "burn" and used < 100 and not dry:
            rec["burn_wake"] = "ok" if _run_hook("USAGE_GUARD_WAKE_CMD") else "no-hook-or-failed"
            _atomic_write(STATE_PATH, rec)

        # push only on a state change
        if alarm and not dry and rec["state"] != prev.get("state"):
            ok = _run_hook("USAGE_GUARD_NOTIFY_CMD", f"Bot usage: {rec['state'].upper()}. {banner(rec)}")
            print("PUSH_OK" if ok else "PUSH_SKIPPED_OR_FAILED")
    print(("DRY-RUN " if dry else "") + "BANNER: " + banner(rec))
    print(f"STATE={rec['state']} PREV={rec['prev_state']} day={rec['guard_day']}/7 hours_left={rec['hours_left']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
