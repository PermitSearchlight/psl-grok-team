import unittest
from datetime import datetime, timedelta

from project_queue import ALERT_AFTER, ESCALATE_AFTER, Queue

T0 = datetime(2030, 1, 8, 10, 0)
H = timedelta(hours=1)


def mk(state="ok", **kw):
    q = Queue(guard_state=state)
    pid = q.create_project("demo", "owner-bot", **kw)
    return q, pid


class Basics(unittest.TestCase):
    def test_waits_for_releases_only_when_inputs_done(self):
        q, pid = mk()
        a = q.add_piece(pid, bot="desk-a", title="a", deadline=T0 + 5 * H)
        b = q.add_piece(pid, bot="owner-bot", title="b", deadline=T0 + 6 * H, waits_for=[a])
        q.tick(T0)
        self.assertEqual(q.projects[pid]["pieces"][b]["status"], "blocked")
        q.complete(pid, a, T0 + H)
        self.assertEqual(q.projects[pid]["pieces"][b]["status"], "queued")   # released the moment inputs landed

    def test_deadline_is_latest_wake_whole_queue_cleared(self):
        q, pid = mk()
        q.add_piece(pid, bot="desk-a", title="far", deadline=T0 + 20 * H)
        q.add_piece(pid, bot="desk-a", title="soon", deadline=T0 + 2 * H)
        q.tick(T0)
        work = q.work_list("desk-a", T0)                    # woken at T0: nothing is due, all of it is listed
        self.assertEqual([i.text.split(": ")[1] for i in work], ["soon", "far"])

    def test_refuses_deadline_for_bot_with_no_wake_path(self):
        q, pid = mk()
        with self.assertRaises(ValueError):
            q.add_piece(pid, bot="desk-b", title="x", deadline=T0 + H)        # route yes, enabled no
        q2, pid2 = mk(important=True)
        q2.add_piece(pid2, bot="desk-b", title="x", deadline=T0 + H)           # important is guaranteed
        with self.assertRaises(ValueError):
            q.add_piece(pid, bot="nobody", title="x", deadline=T0 + H)


class Priority(unittest.TestCase):
    def build(self, state="ok"):
        q, pid = mk(state, human_review=True)
        a = q.add_piece(pid, bot="desk-a", title="a", deadline=T0 + 9 * H)
        b = q.add_piece(pid, bot="owner-bot", title="b", deadline=T0 + 9 * H)           # parallel with a
        c = q.add_piece(pid, bot="desk-a", title="c", deadline=T0 + 9 * H, waits_for=[a, b])
        return q, pid, a, b, c

    def test_cascade_parallel_instant_next_and_review(self):
        q, pid, a, b, c = self.build()
        res = q.set_priority(pid, by="human", reason="launch", now=T0)
        self.assertEqual({bot for bot, _ in res["wakes"]}, {"desk-a", "owner-bot"})   # side-by-side pieces both fire
        self.assertTrue(all(p["deadline"] == T0 for p in q.projects[pid]["pieces"].values()))
        q.complete(pid, a, T0 + 5 * timedelta(minutes=1))
        self.assertEqual(q.projects[pid]["pieces"][c]["status"], "blocked")           # still waits for b
        n = len(q.wakes)
        q.complete(pid, b, T0 + 10 * timedelta(minutes=1))
        self.assertEqual(q.projects[pid]["pieces"][c]["status"], "queued")            # instant next
        self.assertGreater(len(q.wakes), n)
        q.complete(pid, c, T0 + 20 * timedelta(minutes=1))
        self.assertEqual(q.pushes[-1][1], "Ready for review")                         # immediate, no digest wait
        q.approve(pid, T0 + H)
        self.assertEqual(q.projects[pid]["status"], "complete")
        self.assertIsNone(q.projects[pid]["priority"])                                # back to normal pacing

    def test_block_goes_to_owner_and_human_only_when_needed(self):
        q, pid, a, b, c = self.build()
        q.set_priority(pid, by="human", reason="launch", now=T0)
        q.block(pid, a, "input file missing", T0 + H)
        self.assertEqual(q.wakes[-1][1], "owner-bot")
        self.assertEqual(q.projects[pid]["pieces"][a]["status"], "stuck")
        self.assertFalse(any(p[1] == "Needs you" for p in q.pushes))
        q.block(pid, b, "only the human can approve this", T0 + H, human_only=True)
        self.assertTrue(any(p[1] == "Needs you" for p in q.pushes))

    def test_reason_required(self):
        q, pid, *_ = self.build()
        with self.assertRaises(ValueError):
            q.set_priority(pid, by="human", reason=" ", now=T0)


class Guard(unittest.TestCase):
    def test_caution_priority_plus_small_past_due_only(self):
        q, pid = mk("caution")
        q.add_piece(pid, bot="desk-a", title="big", deadline=T0 - H, size="L")
        q.add_piece(pid, bot="desk-a", title="small", deadline=T0 - H, size="S")
        q.add_piece(pid, bot="desk-a", title="future", deadline=T0 + H, size="S")
        q.tick(T0)                                     # all three are queued, but only one may run
        self.assertEqual([i.text.split(": ")[1] for i in q.work_list("desk-a", T0)], ["small"])
        held = [i for i in q.items.values() if not q.allowed(i, T0)]
        self.assertEqual(len(held), 2)
        q.guard_state = "ok"                           # after the reset: held items go first, deadline order
        self.assertEqual([i.text.split(": ")[1] for i in q.work_list("desk-a", T0)], ["big", "small", "future"])

    def test_urgent_or_important_do_not_bypass_the_guard(self):
        q, pid = mk("caution", important=True)
        q.add_piece(pid, bot="desk-a", title="x", deadline=T0 + H, size="M", urgent=True)
        q.tick(T0)
        self.assertEqual(q.work_list("desk-a", T0), [])

    def test_stop_runs_only_overridden_priority(self):
        q, pid = mk("cease")
        q.add_piece(pid, bot="desk-a", title="small past due", deadline=T0 - H, size="S")
        q.tick(T0)
        self.assertEqual(q.work_list("desk-a", T0), [])                         # nothing, even small past-due
        q2, pid2 = mk("cease")
        k = q2.add_piece(pid2, bot="desk-a", title="a", deadline=T0 + 9 * H)
        q2.set_priority(pid2, by="human", reason="r", now=T0)                   # no override: held
        self.assertEqual(q2.work_list("desk-a", T0), [])
        q3, pid3 = mk("cease")
        q3.add_piece(pid3, bot="desk-a", title="a", deadline=T0 + 9 * H)
        q3.set_priority(pid3, by="human", reason="r", now=T0, override_stop=True)
        self.assertEqual(len(q3.work_list("desk-a", T0)), 1)

    def test_caution_runs_priority_without_override(self):
        q, pid = mk("caution")
        q.add_piece(pid, bot="desk-a", title="a", deadline=T0 + 9 * H)
        q.set_priority(pid, by="human", reason="r", now=T0)
        self.assertEqual(len(q.work_list("desk-a", T0)), 1)

    def test_held_items_do_not_trip_the_alarm(self):
        q, pid = mk("cease")
        q._enqueue(bot="desk-a", text="x", size="M", deadline=T0)
        self.assertEqual(q.deadman(T0 + 2 * H), [])


class DeadMan(unittest.TestCase):
    def test_escalate_at_10_push_at_30_once(self):
        q, pid = mk()
        it = q._enqueue(bot="desk-a", text="x", size="S", deadline=T0)
        self.assertEqual(q.deadman(T0 + ESCALATE_AFTER - timedelta(minutes=1)), [])
        self.assertEqual(q.deadman(T0 + ESCALATE_AFTER), [("escalate", it.id)])
        self.assertEqual(q.wakes[-1][1], "watcher")
        self.assertEqual(q.deadman(T0 + ALERT_AFTER), [("push", it.id)])
        self.assertTrue(q.pushes[-1][3])                                              # high priority
        self.assertEqual(q.deadman(T0 + 2 * H), [])                                   # never repeats
        it.done = True


class Cost(unittest.TestCase):
    def test_cost_rows_and_average(self):
        q, pid = mk()
        a = q.add_piece(pid, bot="desk-a", title="a", deadline=T0 + H)
        b = q.add_piece(pid, bot="desk-a", title="b", deadline=T0 + H)
        q.tick(T0)
        q.complete(pid, a, T0, meter_before=10.0, meter_after=10.4)
        q.complete(pid, b, T0, meter_before=10.4, meter_after=10.6)
        self.assertEqual(q.average_cost("S"), 0.3)
        self.assertIsNone(q.average_cost("L"))                                        # no invented averages
        self.assertEqual(len(q.cost_csv().strip().splitlines()), 3)


if __name__ == "__main__":
    unittest.main()
