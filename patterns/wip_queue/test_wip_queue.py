import os, subprocess, sys, tempfile, unittest, pathlib

HERE = pathlib.Path(__file__).parent


class QueueTests(unittest.TestCase):
    def run_q(self, *args):
        env = dict(os.environ, WIP_QUEUE=self.q, USAGE_GUARD_STATE=self.q + ".none")
        return subprocess.run([sys.executable, str(HERE / "wip_queue.py"), *args], capture_output=True, text=True, env=env).stdout

    def test_rank_and_done(self):
        self.q = tempfile.mkdtemp() + "/q.jsonl"
        a = self.run_q("add", "--bot", "desk-a", "--item", "normal job", "--size", "S", "--must-before-reset", "no",
                       "--priority", "normal", "--resume", "see notes").strip()
        b = self.run_q("add", "--bot", "desk-b", "--item", "blocker job", "--size", "M", "--must-before-reset", "yes",
                       "--priority", "blocker", "--resume", "see notes").strip()
        out = self.run_q("rank")
        self.assertLess(out.index(b), out.index(a))            # blockers rank first
        self.run_q("done", b)
        self.assertNotIn(b, self.run_q("list"))


if __name__ == "__main__":
    unittest.main()
