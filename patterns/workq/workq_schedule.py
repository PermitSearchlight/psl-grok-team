#!/usr/bin/env python3
"""Category + size -> due time. Bots tag the work; a script (never a bot) computes when it is due.

Categories
  outside_comm      message to an outside party: send by 15:45 recipient-local, minus the work time;
                    after hours / weekends -> 08:00 next business day; too late for today -> immediate
  pipeline_failure  immediate, any hour (one scripted retry may wait 15 minutes first)
  human_request     asked for by the human: due in 2 h inside the day window, otherwise at day-window start
  doc_update        entry for the shared decision document: next nightly merge (18:15 local)
  internal_build    deadline minus work time; no deadline -> rides the bot's next normal wake

Sizes: S = 30 min, M = 2 h, L = 6 h of work time.
Weekends are skipped; add a holiday set for your region if you need one.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

HOME_TZ = ZoneInfo("America/Los_Angeles")
CATEGORIES = ("outside_comm", "pipeline_failure", "human_request", "doc_update", "internal_build")
WORK_TIME = {"S": timedelta(minutes=30), "M": timedelta(hours=2), "L": timedelta(hours=6)}
SEND_BY = (15, 45)
BIZ_OPEN, BIZ_CLOSE = 8, 17
DAY_WINDOW_START = 7
MERGE_AT = (18, 15)
RETRY_WAIT = timedelta(minutes=15)


@dataclass
class Result:
    category: str
    priority: str                 # "immediate" | "scheduled"
    due_at: datetime | None       # None for immediate, or when it rides the next wake
    rule: str


def is_business_day(d: date) -> bool:
    return d.weekday() < 5


def at(d: date, hh: int, mm: int, tz: ZoneInfo) -> datetime:
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=tz)


def next_business_open(now: datetime, tz: ZoneInfo) -> datetime:
    local = now.astimezone(tz)
    if is_business_day(local.date()) and local < at(local.date(), BIZ_OPEN, 0, tz):
        return at(local.date(), BIZ_OPEN, 0, tz)
    d = local.date() + timedelta(days=1)
    while not is_business_day(d):
        d += timedelta(days=1)
    return at(d, BIZ_OPEN, 0, tz)


def in_business_hours(now: datetime, tz: ZoneInfo) -> bool:
    local = now.astimezone(tz)
    return is_business_day(local.date()) and at(local.date(), BIZ_OPEN, 0, tz) <= local < at(local.date(), BIZ_CLOSE, 0, tz)


def compute(category: str, size: str = "S", now: datetime | None = None, recipient_tz: str | None = None,
            deadline: datetime | None = None, script_retry: bool = False) -> Result:
    now = (now or datetime.now(HOME_TZ)).replace(microsecond=0)
    work = WORK_TIME.get(size, WORK_TIME["S"])
    if category not in CATEGORIES:                        # unknown tag: do not drop it, treat as internal
        category = "internal_build"

    if category == "pipeline_failure":
        if script_retry:
            return Result(category, "scheduled", now + RETRY_WAIT, "script-retry-wait")
        return Result(category, "immediate", None, "immediate")

    if category == "outside_comm":
        tz = ZoneInfo(recipient_tz) if recipient_tz else HOME_TZ
        local = now.astimezone(tz)
        if in_business_hours(local, tz):
            due = at(local.date(), *SEND_BY, tz) - work
            if due <= local:
                return Result(category, "immediate", None, "too-late-for-today")
            return Result(category, "scheduled", due, "same-day")
        return Result(category, "scheduled", next_business_open(local, tz), "next-business-open")

    if category == "human_request":
        if now.hour >= DAY_WINDOW_START:
            return Result(category, "scheduled", now + timedelta(hours=2), "within-2h")
        return Result(category, "scheduled", now.replace(hour=DAY_WINDOW_START, minute=0, second=0), "day-start")

    if category == "doc_update":
        due = now.replace(hour=MERGE_AT[0], minute=MERGE_AT[1], second=0)
        return Result(category, "scheduled", due if due > now else due + timedelta(days=1), "nightly-merge")

    if deadline is not None:
        due = deadline - work
        if due <= now:
            return Result(category, "immediate", None, "deadline-minus-work-passed")
        return Result(category, "scheduled", due, "deadline-minus-work")
    return Result(category, "scheduled", None, "rides-next-wake")


if __name__ == "__main__":
    import sys
    print(compute(*(sys.argv[1:2] or ["internal_build"]), *(sys.argv[2:3] or ["S"])))
