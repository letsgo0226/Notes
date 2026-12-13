import unittest
from backtest_st02 import D, sample, run


class Historical(unittest.TestCase):
    def test_constant(self):
        rows = [(i*86400000, D(50000), D(50000)) for i in range(24)]
        self.assertEqual(run(rows)["net"], 0)
        self.assertEqual(run(rows, True)["net"], D("-0.06"))
        self.assertEqual(run(rows, True, 0)["net"], D("-0.04"))

    def test_delay(self):
        rows = [(i*86400000, D(50000), D(50000)) for i in range(24)]
        rows[20] = (20*86400000, D(50000), D(51000))
        self.assertEqual(run(rows)["events"][0], (21*86400, "BUY", "50000"))

    def test_bad_series(self):
        rows = sample()
        for bad in (rows[:10], rows[:30]+rows[31:], rows[::-1]):
            with self.assertRaises(ValueError):
                run(bad)

    def test_costs(self):
        for hold in (False, True):
            a, b = [run(sample(), hold, n) for n in (0, 20)]
            self.assertEqual(a["gross"], b["gross"])
            self.assertGreater(a["net"], b["net"])
            self.assertEqual(len(a["events"]), 2*a["trades"])
