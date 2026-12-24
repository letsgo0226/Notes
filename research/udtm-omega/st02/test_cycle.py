import copy,json,sys,unittest
from pathlib import Path
from cycle import ROOT,anchor,approved,cycle,validate
class ST02(unittest.TestCase):
    def test_all_cycle_boundaries(self):
        full=cycle(16)
        for n in range(len(full["events"])+1):
            c=cycle(n)
            self.assertEqual(cycle(16,c,anchor(c)),full)
    def test_wrong_anchor(self):
        prior=cycle(2)
        for a in (None,anchor(cycle(3)),{**anchor(prior),"sequence":True}):
            with self.assertRaises(ValueError):cycle(2,prior,a)
    def test_tamper_even_after_rehash(self):
        c=cycle(2);c["events"][1]["certificate"]["config"][1]+=1
        with self.assertRaises(ValueError):cycle(1,c,anchor(c))
    def test_bad_order_and_status(self):
        for c in (cycle(2),cycle(2)):
            c["events"].reverse()
            with self.assertRaises(ValueError):cycle(1,c,anchor(c))
        c=cycle(1);c["events"][0]["status"]="budget"
        with self.assertRaises(ValueError):cycle(1,c,anchor(c))
    def test_budget_and_isolation(self):
        r={e["unit"]:e["status"] for e in cycle(16)["events"]}
        self.assertEqual(r["test-open"],"budget")
        self.assertEqual(r["test-blocked"],"blocked")
        self.assertEqual(r["darc-consent"],"halt")
        with self.assertRaises(ValueError):cycle(17)
    def test_example_semantics(self):
        x={r["unit"]:r["certificate"]["config"] for r in cycle(16)["events"] if r["certificate"]}
        self.assertEqual(x["cl-identity"][3],[[0,"A"],[1,"Z"]])
        self.assertEqual(x["akasha-record"][3],[[0,"0"],[1,"1"]])
        self.assertEqual(x["uhfpc-two-cycle"][3],[[0,"1"]])
        self.assertEqual(x["edrc-filter"][3],[[0,"1"]])
        self.assertEqual(len(x["ucf-transfer"][3]),3)
        self.assertEqual(x["darc-consent"][0],"deny")
        self.assertEqual(x["mirror-veto"][0],"deny")
        self.assertEqual(x["net-copy"][3],[[0,"1"],[1,"1"],[2,"1"]])
if __name__=="__main__":unittest.main(verbosity=2)
