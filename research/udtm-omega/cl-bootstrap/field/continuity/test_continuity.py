import copy,unittest
from bridge import produce,consume
from self_probe import probe
class Continuity(unittest.TestCase):
    def checkpair(self):
        k={"repo":"letsgo0226/Notes","workflow":".github/workflows/cosmic_love_tm.yml","run":1,"job":2,"commit":"a"*40}
        return {**k,"prefix":produce()},k
    def test_fixture_transport(self):
        a,b=self.checkpair()
        self.assertEqual(consume(a,b)["scope"],"reviewed_fixture_only")
    def test_wrong_identity(self):
        a,b=self.checkpair();a["run"]=3
        with self.assertRaises(ValueError):consume(a,b)
    def test_forged_receipt(self):
        a,b=self.checkpair();a["prefix"][3][1][1].append(3)
        with self.assertRaises(ValueError):consume(a,b)
    def test_self_probe(self):
        self.assertEqual(probe()["admission"],"pending_review")
        with self.assertRaises(ValueError):probe(threshold=2)
        with self.assertRaises(ValueError):probe({"n":4,"ops":[[0,0,0,0]]})
if __name__=="__main__":unittest.main(verbosity=2)
