import unittest
from ufa_v1 import report, paths, SOURCE, TARGET


class Adapter(unittest.TestCase):
    def test_ticker_is_not_cash(self):
        r = report({"symbol":"BTCUSDT","price":"48499.99000000"})
        self.assertEqual(r["observation"]["quote"],"USDT")
        self.assertIsNone(r["realized_profit"])
        self.assertEqual(r["withdrawable"],0)
        self.assertEqual(r["decision"],"BLOCK_SETTLEMENT")
        self.assertCountEqual([p["status"] for p in r["routes"]],
                              ["UNKNOWN","UNKNOWN","UNSUPPORTED"])
        self.assertFalse(any("PayPal:funded_sender" in p["nodes"] for p in r["routes"]))

    def test_reject_mixed_payloads(self):
        for bad in ("NaN","-1","0",42,"1E8"):
            with self.assertRaises(ValueError):
                report(dict(symbol="BTCUSDT",price=bad))
        with self.assertRaises(ValueError):
            report(dict(symbol="BTCUSDT",price="1",recipient="example"))

    def test_cycle_and_unknown(self):
        edges = [(SOURCE,"x","YES","fixture"),("x",SOURCE,"YES","fixture")]
        self.assertEqual(list(paths(edges)),[])
        for flag, expected in [("YES","VERIFIED_IN_MODEL"),("bad","UNKNOWN"),("NO","UNSUPPORTED")]:
            result = list(paths(edges+[("x",TARGET,flag,"fixture")]))
            self.assertEqual([p["status"] for p in result],[expected])
