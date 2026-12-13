import unittest
from collections import Counter
from ufa_v2 import Leg, assess, SOURCE, TARGET


class Evidence(unittest.TestCase):
    def test_current(self):
        rows = assess()["routes"]
        self.assertEqual(Counter(r["status"] for r in rows),
                         dict(UNSUPPORTED=4,UNLISTED=1,UNKNOWN=2))
        self.assertEqual(len({tuple(r["path"]) for r in rows}),7)
        self.assertTrue(all(len(set(r["path"]))==len(r["path"]) for r in rows))

    def test_no_implicit_conversion(self):
        self.assertFalse(assess([Leg(SOURCE,"x:USDT","a"),
                                 Leg("x:USD",TARGET,"b")])["routes"])

    def test_checks(self):
        for owner,api,label in [(False,True,"UNSUPPORTED"),(True,None,"UNKNOWN"),
                                (1,True,"UNKNOWN"),(True,True,"MODEL_ONLY")]:
            result = assess([Leg(SOURCE,TARGET,"fixture","YES",owner,api)])
            self.assertEqual(result["routes"][0]["status"],label)
            self.assertEqual(result["decision"],"BLOCK_SETTLEMENT")
            self.assertEqual(result["withdrawable"],0)

    def test_cycle_and_evidence(self):
        legs = [Leg(SOURCE,"x","fixture","YES",True,True),
                Leg("x",SOURCE,"loop"),Leg("x",TARGET,"","YES",True,True)]
        self.assertEqual([r["status"] for r in assess(legs)["routes"]],["UNKNOWN"])
