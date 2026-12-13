import sqlite3
import tempfile
import unittest
from pathlib import Path
from forward_st04 import observe, replay, D


def bars(start):
    return [[i*60000, None, None, None, "50000", None, i*60000+59999]+[None]*5
            for i in range(start,start+21)]


class Pilot(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"pilot.db"
            with self.assertRaises(sqlite3.OperationalError):
                observe(path,bars(0),1200000)
            a = observe(path,bars(0),1200000,True)
            self.assertEqual(a["models"]["hold"]["fills"],0)
            self.assertEqual(a,observe(path,bars(0),1200000))
            with self.assertRaises(ValueError):
                observe(path,bars(2),1320000)
            b = observe(path,bars(1),1260000)
            self.assertEqual(b["models"]["hold"]["fills"],1)
            self.assertEqual(b["withdrawable"],0)
            self.assertEqual(b,observe(path,bars(1),1260000))
            revised = bars(1)
            revised[-2][4] = "51000"
            with self.assertRaises(ValueError):
                observe(path,revised,1260000)

    def test_trail(self):
        prices = [D(40000)]*15+[D(60000)]*6+[D(54000)]
        models = replay(prices)
        self.assertTrue(models["ma"]["next_long"])
        self.assertFalse(models["trail"]["next_long"])
        self.assertTrue(models["trail"]["long"])
        self.assertFalse(replay(prices+[D(53000)])["trail"]["long"])

    def test_budget(self):
        with self.assertRaises(ValueError):
            replay([D(130000)]*21)

    def test_observed_snapshot(self):
        # BTCUSDT 1m from 1797137700000 UTC ms. First 20 warmup, one forward.
        prices = list(map(D, """48083.40 48126.56 48100 48106.37 48104.95
            48528.30 48519.82 48502.81 48474 48418.64 48392.72 48430 48390.16
            48384.93 48429.10 48421.11 48426.11 48471.92 48450.43 48434.62 48457.08""".split()))
        for model in replay(prices).values():
            self.assertEqual(model["fills"],1)
            self.assertEqual(D(model["marked_pnl"]),D("-0.029083939416"))
