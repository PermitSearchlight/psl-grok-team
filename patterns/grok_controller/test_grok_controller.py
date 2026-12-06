import datetime as dt
import importlib
import json
import os
import tempfile
import unittest
from pathlib import Path


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        os.environ.update(GC_BASE=str(self.base), GC_TZ="UTC", GC_RESET_WEEKDAY="0", GC_RESET_HHMM="12:00")
        import grok_controller
        self.gc = importlib.reload(grok_controller)
        (self.base / "held").mkdir()
        for i in range(5):
            (self.base / "held" / f"TASK-{i}.json").write_text(json.dumps({"task": "demo"}))

    def test_release_respects_gap_and_pause(self):
        t0 = dt.datetime(2030, 1, 8, 12, 0, tzinfo=dt.timezone.utc)     # Tuesday, just after a reset
        self.assertIn("released TASK", self.gc.tick(t0))
        (self.base / "held" / "PAUSE").write_text("paused by a human")
        self.assertIn("paused", self.gc.tick(t0 + dt.timedelta(days=2)))

    def test_burn_window_releases_at_short_gap(self):
        reset = dt.datetime(2030, 1, 14, 12, 0, tzinfo=dt.timezone.utc)
        t = reset - dt.timedelta(minutes=60)                              # inside the 98-minute burn window
        st = self.gc.load_state()
        st["week_start"] = self.gc.week_bounds(t)[0].isoformat()
        self.gc.record_meter(st, 40.0)
        self.gc.save_state(st)
        self.assertIn("released TASK", self.gc.tick(t))
        self.assertNotIn("released TASK", self.gc.tick(t + dt.timedelta(minutes=1)))   # 3-minute burn gap not elapsed
        self.assertIn("released TASK", self.gc.tick(t + dt.timedelta(minutes=4)))

    def test_rate_learning(self):
        st = self.gc.load_state()
        st["released"] = ["x"] * 20
        self.gc.record_meter(st, 20.0)                                    # 20 jobs -> 20%: ~1%/job, averaged with 0.5
        self.assertAlmostEqual(st["meter"]["rate"], 0.75, places=2)


if __name__ == "__main__":
    unittest.main()
