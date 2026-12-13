import json
import unittest
from decimal import Decimal as D
from reflect_st07 import certificate, check_trace, reflect, NAMES


class Reflection(unittest.TestCase):
    def test_trace(self):
        for bad in ([1,2,4,5],[1,2,3,4,5,6],[1,2,3,4,4],[True,2,3,4,5]):
            with self.assertRaises(ValueError):
                check_trace(bad)

    def test_tie_and_dominance(self):
        a = dict.fromkeys(NAMES,(D(1),D(1)))
        self.assertEqual(reflect(a)[2],[])
        a["cash"] = (D(2),D(3))
        self.assertEqual(reflect(a),("cash",[],["cash"]))
        a["cash"] = (D(3),D(2))
        with self.assertRaises(ValueError):
            reflect(a)

    def test_snapshot(self):
        payload, digest = certificate()
        self.assertEqual(certificate(),(payload,digest))
        r = json.loads(payload)
        self.assertEqual(len(r["counterexamples"]),3)
        self.assertEqual(r["decision"],"ABSTAIN")
        self.assertEqual(r["settlement"],"BLOCK_SETTLEMENT")
        self.assertEqual(r["withdrawable"],0)
        self.assertFalse(r["live"])
