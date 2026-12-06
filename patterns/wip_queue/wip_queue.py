#!/usr/bin/env python3
"""Shared deferred / end-of-week work queue.
Storage: an append-only JSON-lines file (WIP_QUEUE env var, default ./wip_queue.jsonl).
Records with no kind are treated as eow (end of week).

  wip_queue.py add --bot B --item "one-liner" --size S|M|L --must-before-reset yes|no \
      --priority blocker|human-decision|time-sensitive|normal --resume "note or checkpoint path" \
      [--kind eow|deferred]
      # --kind defaults to eow (current behavior). --must-before-reset is required for eow
      # and optional for deferred (default no).
  wip_queue.py list
  wip_queue.py rank [--kind deferred|eow|all]   # default all; per-bot slices with item ids
      # blockers & human decisions, then time-sensitive, then must-before-reset, then rest
  wip_queue.py done <id>        # mark an item finished
  wip_queue.py clear-week       # close this week's eow items after the reset (optional --week-resets ISO)
      # open deferred items are not dropped; they carry over until done
"""
import argparse, json, os, sys, fcntl, datetime as dt
from pathlib import Path

EV = Path(os.environ.get("WIP_QUEUE", "wip_queue.jsonl"))
STATE = Path(os.environ.get("USAGE_GUARD_STATE", "usage_guard_state.json"))
PRIO = ("blocker", "human-decision", "time-sensitive", "normal")
SIZE = ("S", "M", "L")
KINDS = ("eow", "deferred")

def now():
    return dt.datetime.now().replace(second=0, microsecond=0)

def week_resets(explicit=None):
    if explicit:
        return dt.datetime.fromisoformat(explicit).isoformat(timespec="minutes")
    if STATE.exists():
        wr = json.loads(STATE.read_text()).get("week_resets")
        if wr:
            return wr
    n = now()
    # Next Wednesday 3:12 AM local time (an example weekly reset; set your own)
    days = (2 - n.weekday()) % 7
    r = n.replace(hour=3, minute=12, second=0, microsecond=0) + dt.timedelta(days=days)
    if r <= n:
        r += dt.timedelta(days=7)
    return r.isoformat(timespec="minutes")

def item_kind(i):
    return i.get("kind") or "eow"

def load():
    items, clears = {}, set()
    if EV.exists():
        for line in EV.read_text().splitlines():
            if not line.strip():
                continue
            e = json.loads(line)
            if e.get("op") == "clear-week":
                clears.add(e["week_resets"])
                continue
            i = items.setdefault(e["id"], {"id": e["id"], "history": []})
            i["history"].append(e)
            for k, v in e.items():
                if k != "history" and v is not None:
                    i[k] = v
    for i in items.values():
        # Deferred items carry over until marked done; clear-week only closes eow items.
        if item_kind(i) == "deferred":
            continue
        if i.get("week_resets") in clears and i.get("status") != "cleared":
            i["status"] = "cleared"
    return items

def write(e):
    e["ts"] = now().isoformat(timespec="minutes")
    EV.parent.mkdir(parents=True, exist_ok=True)
    with EV.open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(e) + "\n")

def nextid(items):
    n = max([int(k[2:]) for k in items if k.startswith("Q-")] or [0]) + 1
    return f"Q-{n:03d}"

def open_items(items, week=None, kind="all"):
    wr = week or week_resets()
    out = []
    for i in items.values():
        if i.get("status") != "open":
            continue
        k = item_kind(i)
        if kind != "all" and k != kind:
            continue
        # eow items are week-scoped; deferred items carry over until done
        if k != "deferred" and i.get("week_resets") != wr:
            continue
        out.append(i)
    return out

def rank_key(i):
    p = i.get("priority") or "normal"
    band = 0 if p in ("blocker", "human-decision") else 1 if p == "time-sensitive" else 2 if i.get("must_before_reset") else 3
    return (band, i["id"])

def fmt(i):
    must = " must" if i.get("must_before_reset") else ""
    kind = item_kind(i)
    ktag = f" {kind}" if kind != "eow" else ""
    resume = i.get("resume") or ""
    return f"{i['id']} [{i.get('priority')}]{must}{ktag} {i.get('size')}  {i.get('item')}  resume: {resume}"

def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("add")
    a.add_argument("--bot", required=True)
    a.add_argument("--item", required=True)
    a.add_argument("--size", required=True, choices=SIZE)
    a.add_argument("--must-before-reset", choices=("yes", "no"),
                   help="required for --kind eow; default no for --kind deferred")
    a.add_argument("--priority", required=True, choices=PRIO)
    a.add_argument("--resume", required=True, help="checkpoint path or resume note")
    a.add_argument("--kind", choices=KINDS, default="eow")
    a.add_argument("--week-resets", help="ISO local, default current week from the usage guard")
    s.add_parser("list")
    r = s.add_parser("rank")
    r.add_argument("--kind", choices=("deferred", "eow", "all"), default="all",
                   help="filter open items by kind (default all)")
    d = s.add_parser("done")
    d.add_argument("id", help="item id, for example Q-001")
    c = s.add_parser("clear-week")
    c.add_argument("--week-resets", help="ISO local, default current week")
    c.add_argument("--bot", default="queue-janitor")
    g = p.parse_args()
    items = load()
    if g.cmd == "add":
        if g.must_before_reset is None:
            if g.kind == "eow":
                p.error("--must-before-reset is required when --kind is eow")
            must = False
        else:
            must = g.must_before_reset == "yes"
        wr = week_resets(g.week_resets)
        i = nextid(items)
        write({"id": i, "bot": g.bot, "item": g.item.strip(), "size": g.size,
               "kind": g.kind, "must_before_reset": must, "priority": g.priority,
               "resume": g.resume, "week_resets": wr, "status": "open"})
        print(i)
        return
    if g.cmd == "list":
        rows = open_items(items)
        if not rows:
            print("none")
            return
        for i in sorted(rows, key=lambda x: x["id"]):
            print(f"{i['bot']}\t{fmt(i)}")
        return
    if g.cmd == "rank":
        rows = sorted(open_items(items, kind=g.kind), key=rank_key)
        if not rows:
            print("none")
            return
        # Per-bot slices, each bot's items in global rank order, bots in order of their first appearance
        seen = []
        by = {}
        for i in rows:
            by.setdefault(i["bot"], []).append(i)
            if i["bot"] not in seen:
                seen.append(i["bot"])
        for bot in seen:
            print(f"BOT: {bot}")
            for i in by[bot]:
                print(f"  {fmt(i)}")
        return
    if g.cmd == "done":
        if g.id not in items:
            print(f"unknown id: {g.id}", file=sys.stderr)
            sys.exit(1)
        if items[g.id].get("status") == "done":
            print(f"{g.id} already done")
            return
        write({"id": g.id, "status": "done"})
        print(f"done {g.id}")
        return
    # clear-week: close eow items for the week only; deferred items carry over
    wr = week_resets(g.week_resets)
    n = len(open_items(items, wr, kind="eow"))
    write({"op": "clear-week", "bot": g.bot, "week_resets": wr, "cleared": n})
    print(f"cleared {n} item(s) for week_resets={wr}")

if __name__ == "__main__":
    main()
