import unittest
from datetime import datetime, timedelta

from workq_schedule import HOME_TZ, compute


class Tests(unittest.TestCase):
    def test_outside_comm_same_day_and_late(self):
        tue_10am = datetime(2030, 1, 8, 10, 0, tzinfo=HOME_TZ)
        r = compute("outside_comm", "M", tue_10am)
        self.assertEqual((r.priority, r.due_at.hour, r.due_at.minute), ("scheduled", 13, 45))   # 15:45 minus 2 h
        late = datetime(2030, 1, 8, 15, 30, tzinfo=HOME_TZ)
        self.assertEqual(compute("outside_comm", "M", late).priority, "immediate")

    def test_weekend_goes_to_monday_open(self):
        sat = datetime(2030, 1, 12, 11, 0, tzinfo=HOME_TZ)
        r = compute("outside_comm", "S", sat)
        self.assertEqual((r.due_at.weekday(), r.due_at.hour), (0, 8))

    def test_pipeline_immediate_and_deadline(self):
        now = datetime(2030, 1, 8, 10, 0, tzinfo=HOME_TZ)
        self.assertEqual(compute("pipeline_failure", now=now).priority, "immediate")
        r = compute("internal_build", "L", now, deadline=now + timedelta(hours=10))
        self.assertEqual(r.due_at, now + timedelta(hours=4))


if __name__ == "__main__":
    unittest.main()
