import datetime as dt
import unittest

from usage_guard import decide

RESET = dt.datetime(2030, 1, 9, 3, 12)          # a Wednesday; week runs Wed 3:12 -> Wed 3:12


class DecideTests(unittest.TestCase):
    def at(self, hours_after_start, used):
        return decide(used, RESET, RESET - dt.timedelta(days=7) + dt.timedelta(hours=hours_after_start))

    def test_ok_caution_cease_on_day_one(self):
        self.assertEqual(self.at(2, 5)["state"], "ok")
        self.assertEqual(self.at(2, 10)["state"], "caution")      # allowance 12.85, margin 3
        self.assertEqual(self.at(2, 13)["state"], "cease")

    def test_allowance_rolls_forward(self):
        self.assertEqual(self.at(24 * 3 + 1, 30)["allowance_pct"], 51.4)   # day 4
        self.assertEqual(self.at(24 * 3 + 1, 30)["state"], "ok")

    def test_burn_window_and_hard_cease(self):
        t = RESET - dt.timedelta(hours=3)                      # inside [reset-3h12m, reset-1h12m)
        self.assertEqual(decide(60, RESET, t)["state"], "burn")
        self.assertEqual(decide(100, RESET, t)["state"], "cease")

    def test_final_and_prefinal(self):
        self.assertEqual(decide(60, RESET, RESET - dt.timedelta(hours=4.5))["state"], "prefinal")
        self.assertEqual(decide(60, RESET, RESET - dt.timedelta(hours=1))["state"], "final")


if __name__ == "__main__":
    unittest.main()
