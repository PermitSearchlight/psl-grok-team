import datetime as dt
import importlib
import os
import tempfile
import unittest
from pathlib import Path


class DigestTests(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        os.environ.update(STATUS_DIR=str(self.d), CADENCE_CONF=str(self.d / "c.conf"), NOTIFY_CMD="")
        import job_digest
        self.m = importlib.reload(job_digest)
        self.now = dt.datetime(2030, 1, 8, 12, 0, tzinfo=dt.timezone.utc)

    def write(self, job, state, hours_ago):
        ts = (self.now - dt.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (self.d / f"{job}.status").write_text(f"{state} {ts} {job} detail\n")

    def test_daily_job_not_stale_until_1_5x(self):
        (self.d / "c.conf").write_text("nightly 24\n")
        self.write("nightly", "OK", 30)            # 30 h < 36 h: fine
        self.m.run(self.now)
        self.assertTrue((self.d / "_digest.txt").read_text().startswith("OK"))
        self.write("nightly", "OK", 37)            # 37 h > 36 h: stale
        self.m.run(self.now)
        self.assertIn("STALE", (self.d / "_digest.txt").read_text())

    def test_fail_reported_quiet_ignored(self):
        self.write("a", "FAIL", 1)
        self.write("b", "IDLE", 999)
        self.m.run(self.now)
        text = (self.d / "_digest.txt").read_text()
        self.assertIn("a: FAIL", text)
        self.assertNotIn("b:", text)


if __name__ == "__main__":
    unittest.main()
