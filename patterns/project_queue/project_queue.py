#!/usr/bin/env python3
"""Project queue: pieces, waits-for, deadline = latest wake, priority cascade, guard rules,
missed-deadline alarm and a per-item cost log. Standard library only.

This is a small reference implementation of the pattern (not a copy of any production file).
Wake and notify are injectable hooks: by default they only record what they would have done.

Ideas in one place
  * A project has an owner and pieces. A piece has a bot, a size (S/M/L), a deadline and waits-for.
  * A piece enters its bot's queue only when everything it waits for is done.
  * A deadline is the LATEST a bot may wake, never the earliest it may work. When a bot wakes
    with the guard ok, it clears its WHOLE queue in deadline order.
  * Priority mode: every open piece is due now, ready pieces are pushed and their bots woken at
    once, and each finished piece immediately releases the next ones (the cascade).
  * A piece that fails or blocks wakes the project owner at once (or goes to the human if only
    the human can fix it). A finished project that needs human review notifies immediately.
  * Guard states: ok | caution (slowdown) | cease (full stop). Restricted states hold normal work
    in the queue (see `allowed`): caution allows priority plus small past-due items; cease allows
    only priority work the human overrode the stop for.
  * Dead-man: 10 min after a missed deadline an escalation wake goes to a watcher bot;
    30 min after, the human gets one high-priority push.
  * Cost log: usage meter before and after each item, appended to a CSV.
"""
from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

RESTRICTED = ("caution", "cease")
LEAD = {"S": timedelta(minutes=15), "M": timedelta(minutes=45), "L": timedelta(minutes=120)}
ESCALATE_AFTER = timedelta(minutes=10)
ALERT_AFTER = timedelta(minutes=30)
COST_FIELDS = ["ts", "bot", "item_id", "size", "prio", "guard_state", "meter_before", "meter_after", "delta_pct"]


def default_config() -> dict:
    """Example config. Bots are examples; wake paths say whether a bot can be woken at all."""
    return {
        "watcher_bot": "watcher",
        "wake_paths": {
            "owner-bot": {"route": True, "enabled": True},
            "desk-a": {"route": True, "enabled": True},
            "desk-b": {"route": True, "enabled": False},
            "watcher": {"route": True, "enabled": True},
        },
    }


@dataclass
class Item:
    id: str
    bot: str
    text: str
    size: str
    deadline: datetime
    immediate: bool = False
    prio: bool = False
    stop_override: bool = False
    important: bool = False
    urgent: bool = False
    ref: str = ""
    done: bool = False
    esc_sent: bool = False
    alert_sent: bool = False


@dataclass
class Queue:
    cfg: dict = field(default_factory=default_config)
    guard_state: str = "ok"
    projects: dict = field(default_factory=dict)
    items: dict = field(default_factory=dict)
    wakes: list = field(default_factory=list)      # (time, bot, reason, item ids to do)
    pushes: list = field(default_factory=list)     # (time, title, body, high)
    cost_rows: list = field(default_factory=list)
    _seq: int = 0
    _pseq: int = 0

    # ---- guard rules ----------------------------------------------------------------
    @staticmethod
    def past_due(item: Item, now: datetime) -> bool:
        return item.deadline <= now

    def allowed(self, item: Item, now: datetime, state: str | None = None) -> bool:
        """May this item be worked or woken under the guard state?
        ok: everything. caution (slowdown): priority work, plus small items already past deadline.
        cease (full stop): only priority work the human explicitly overrode the stop for.
        Held items stay in the queue and go first, in deadline order, after the reset."""
        state = state or self.guard_state
        if state not in RESTRICTED:
            return True
        if item.prio:
            return state == "caution" or item.stop_override
        return state == "caution" and item.size == "S" and self.past_due(item, now)

    @staticmethod
    def order_key(item: Item):
        return (0 if item.prio else 1, 0 if item.immediate else 1, item.deadline, item.id)

    # ---- wake paths -----------------------------------------------------------------
    def check_wake_path(self, bot: str, *, guaranteed: bool) -> None:
        """Refuse a timed item for a bot that nothing could wake."""
        p = self.cfg["wake_paths"].get(bot) or {}
        if p.get("route") and (p.get("enabled") or guaranteed):
            return
        raise ValueError(f"REFUSED: {bot} has no working wake path for a deadline item")

    def wake(self, bot: str, now: datetime, reason: str) -> list[str]:
        """Record a wake. The bot is told which item ids it may do under the current guard."""
        todo = [i.id for i in sorted(self._open(bot), key=self.order_key) if self.allowed(i, now)]
        self.wakes.append((now, bot, reason, todo))
        return todo

    def work_list(self, bot: str, now: datetime) -> list[Item]:
        """What a woken bot does: the WHOLE queue (guard ok) in deadline order, due or not."""
        return [i for i in sorted(self._open(bot), key=self.order_key) if self.allowed(i, now)]

    def _open(self, bot: str):
        return [i for i in self.items.values() if i.bot == bot and not i.done]

    def _enqueue(self, **kw) -> Item:
        self._seq += 1
        it = Item(id=f"Q-{self._seq:03d}", **kw)
        self.items[it.id] = it
        return it

    # ---- projects -------------------------------------------------------------------
    def create_project(self, title, owner, *, important=False, human_review=False) -> str:
        self._pseq += 1
        pid = f"P-{self._pseq:03d}"
        self.projects[pid] = {"id": pid, "title": title, "owner": owner, "important": important,
                              "human_review": human_review, "status": "active", "priority": None,
                              "pieces": {}, "log": []}
        return pid

    def add_piece(self, pid, *, bot, title, deadline, waits_for=(), size="S", urgent=False, now=None) -> str:
        p = self.projects[pid]
        for w in waits_for:
            if w not in p["pieces"]:
                raise ValueError(f"waits-for unknown piece {w}")
        prio = bool(p["priority"])
        if prio and now is not None:
            deadline = now
        if bot != "human":
            self.check_wake_path(bot, guaranteed=p["important"] or urgent or prio)
        kid = f"K{len(p['pieces']) + 1}"
        p["pieces"][kid] = {"id": kid, "bot": bot, "title": title, "deadline": deadline,
                            "waits_for": list(waits_for), "size": size, "urgent": urgent,
                            "status": "blocked" if waits_for else "ready", "item": None}
        return kid

    def _deps_met(self, p, pc) -> bool:
        return all(p["pieces"][w]["status"] == "done" for w in pc["waits_for"])

    def _release(self, p, pc, now) -> bool:
        prio = p["priority"]
        if prio:
            if self.guard_state == "cease" and not prio["override_stop"]:
                return False
            pc["deadline"] = now                       # priority means due now
        if pc["bot"] == "human":
            pc["status"] = "review"
            return True
        it = self._enqueue(bot=pc["bot"], text=f"[{p['id']}/{pc['id']}] {p['title']}: {pc['title']}",
                           size=pc["size"], deadline=pc["deadline"],
                           immediate=bool(p["important"] or pc["urgent"] or prio),
                           prio=bool(prio), stop_override=bool(prio and prio["override_stop"]),
                           important=p["important"], urgent=pc["urgent"], ref=f"{p['id']}:{pc['id']}")
        pc["item"], pc["status"] = it.id, "queued"
        return True

    def tick(self, now: datetime) -> dict:
        """Unblock, release, flag past-due, finish. Priority projects wake released bots at once."""
        res = {"released": [], "wakes": [], "completed": [], "past_due": []}
        wake_bots: dict = {}
        for p in self.projects.values():
            if p["status"] != "active":
                continue
            prio = bool(p["priority"])
            for pc in p["pieces"].values():
                if pc["status"] == "blocked" and self._deps_met(p, pc):
                    pc["status"] = "ready"
            for pc in p["pieces"].values():
                if pc["status"] == "ready" and self._release(p, pc, now):
                    res["released"].append(f"{p['id']}/{pc['id']}")
                    if prio and pc["bot"] != "human":
                        wake_bots.setdefault(pc["bot"], f"priority cascade {p['id']}/{pc['id']}")
            if not prio:
                for pc in p["pieces"].values():
                    if pc["status"] in ("blocked", "ready") and pc["deadline"] < now and not pc.get("alerted"):
                        pc["alerted"] = True
                        res["past_due"].append(f"{p['id']}/{pc['id']}")
                        self._enqueue(bot=p["owner"], text=f"[{p['id']}] PAST DUE piece {pc['id']}", size="S",
                                      deadline=now, immediate=p["important"], important=p["important"])
            self._finish_check(p, now, res)
        for bot, why in wake_bots.items():
            res["wakes"].append((bot, self.wake(bot, now, why)))
        return res

    def _finish_check(self, p, now, res) -> None:
        pcs = list(p["pieces"].values())
        if not pcs or any(x["status"] != "done" for x in pcs):
            return
        if p["human_review"] and not p.get("review_requested"):
            p["review_requested"] = now                # immediate, not on the next scheduled digest
            self.pushes.append((now, "Ready for review", f"{p['id']} {p['title']}", False))
            return
        if p["human_review"] and not p.get("review_done"):
            return
        p["status"] = "complete"
        if p["priority"]:
            p["important"] = p["priority"]["prev_important"]
            p["priority"] = None                        # back to normal pacing
        res["completed"].append(p["id"])

    def approve(self, pid, now) -> None:
        p = self.projects[pid]
        p["review_done"] = True
        self._finish_check(p, now, {"completed": []})

    def set_priority(self, pid, *, by, reason, now, override_stop=False) -> dict:
        """Everything open is due now; ready pieces are pushed and their bots woken."""
        if not reason.strip():
            raise ValueError("a reason is required for priority mode")
        p = self.projects[pid]
        p["priority"] = {"by": by, "reason": reason, "override_stop": override_stop,
                         "prev_important": p["important"]}
        p["important"] = True
        for pc in p["pieces"].values():
            if pc["status"] in ("done", "review"):
                continue
            pc["deadline"] = now
            it = self.items.get(pc["item"]) if pc["item"] else None
            if it and not it.done:
                it.deadline, it.immediate, it.prio, it.stop_override = now, True, True, override_stop
        res = self.tick(now)
        woken = {b for b, _ in res["wakes"]}
        for pc in p["pieces"].values():                 # already-queued pieces: wake their bots too
            if pc["status"] == "queued" and pc["bot"] not in woken:
                woken.add(pc["bot"])
                res["wakes"].append((pc["bot"], self.wake(pc["bot"], now, f"priority set on {pid}")))
        return res

    def complete(self, pid, kid, now, *, meter_before=None, meter_after=None) -> dict:
        p = self.projects[pid]
        pc = p["pieces"][kid]
        it = self.items.get(pc["item"]) if pc["item"] else None
        if it:
            it.done = True
            if meter_before is not None and meter_after is not None:
                self.log_cost(it, now, meter_before, meter_after)
        pc["status"] = "done"
        return self.tick(now)                           # the next pieces fire right now

    def block(self, pid, kid, reason, now, *, human_only=False) -> None:
        """A piece failed or is stuck. It goes to the owner now; the human only if only they can fix it."""
        p = self.projects[pid]
        p["pieces"][kid]["status"] = "needs_human" if human_only else "stuck"
        self._enqueue(bot=p["owner"], text=f"[{pid}/{kid}] BLOCKED: {reason}", size="S", deadline=now,
                      immediate=True, prio=bool(p["priority"]), ref=f"{pid}:{kid}:blocked",
                      stop_override=bool(p["priority"] and p["priority"]["override_stop"]))
        self.wake(p["owner"], now, f"{pid}/{kid} blocked")
        if human_only:
            self.pushes.append((now, "Needs you", f"{pid}/{kid}: {reason}", True))

    # ---- missed-deadline alarm ------------------------------------------------------
    def deadman(self, now: datetime) -> list[tuple]:
        """Item still open 10 min after its deadline: wake the watcher. 30 min: one high push."""
        out = []
        for it in sorted(self.items.values(), key=lambda i: i.id):
            if it.done or not self.allowed(it, now):    # work our own guard is holding is not "missed"
                continue
            late = now - it.deadline
            if late >= ESCALATE_AFTER and not it.esc_sent:
                it.esc_sent = True
                self.wake(self.cfg["watcher_bot"], now, f"{it.bot} missed {it.id}")
                out.append(("escalate", it.id))
            if late >= ALERT_AFTER and not it.alert_sent:
                it.alert_sent = True
                self.pushes.append((now, "MISSED DEADLINE", f"{it.bot} missed {it.id} by {int(late.total_seconds() // 60)} min", True))
                out.append(("push", it.id))
        return out

    def start_by(self, it: Item) -> datetime:
        return it.deadline - LEAD[it.size]

    # ---- cost log -------------------------------------------------------------------
    def log_cost(self, it: Item, now, before: float, after: float) -> None:
        self.cost_rows.append({"ts": now.isoformat(timespec="minutes"), "bot": it.bot, "item_id": it.id,
                               "size": it.size, "prio": int(it.prio), "guard_state": self.guard_state,
                               "meter_before": before, "meter_after": after,
                               "delta_pct": round(after - before, 4)})

    def average_cost(self, size: str) -> float | None:
        v = [r["delta_pct"] for r in self.cost_rows if r["size"] == size and r["delta_pct"] >= 0]
        return round(sum(v) / len(v), 4) if v else None

    def cost_csv(self) -> str:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=COST_FIELDS)
        w.writeheader()
        w.writerows(self.cost_rows)
        return buf.getvalue()


if __name__ == "__main__":
    print(json.dumps(default_config(), indent=2))
