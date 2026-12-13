import unittest
import json
from ufa_v2 import assess
from ufa_v3 import GRAPH, advance, verify_vm


class Dovetail(unittest.TestCase):
    def test_frontier(self):
        first = advance(2)
        second = advance(2,first)
        self.assertEqual([x[2] for x in second["queue"][:2]],[3,1])
        self.assertEqual(second["decision"],"BLOCK_SETTLEMENT")

    def test_resume(self):
        state = advance(17)
        while state["queue"]:
            state = advance(17,json.loads(json.dumps(state)))
        self.assertEqual(state,advance(10000))
        expected = {tuple(r["path"]):r["status"] for r in assess(GRAPH)["routes"]}
        self.assertEqual(len(state["routes"]),9)
        self.assertEqual({tuple(r["path"]):r["status"] for r in state["routes"]},expected)
        self.assertEqual(state["withdrawable"],0)

    def test_tamper(self):
        for key,val in (("graph","other"),("steps",True),("withdrawable",1),("queue",[])):
            with self.assertRaises(ValueError):
                advance(1,dict(advance(3),**{key:val}))
        with self.assertRaises(ValueError):
            advance(0)

    def test_direction_and_vm(self):
        routes = advance(10000)["routes"]
        for token in ("Kraken","Crypto.com"):
            matches = [r for r in routes if token in str(r["path"])]
            self.assertEqual(len(matches),1)
            self.assertEqual(matches[0]["status"],"UNSUPPORTED")
            verify_vm(matches[0])
        with self.assertRaises(ValueError):
            verify_vm(dict(routes[0],status="MODEL_ONLY"))
