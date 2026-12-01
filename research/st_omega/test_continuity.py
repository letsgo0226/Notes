import unittest, copy
from engine import initial, step
from continuity import seal, accept

class Continuity(unittest.TestCase):
    def setUp(self):
        self.key = b"synthetic-test-only-key-not-secret"
        self.anchor = dict(sequence=0,digest="genesis",state=initial())
        self.s = step(initial(),1,"-2","50")
        self.e = seal(self.s,1,"genesis",self.key)
    def test_resume(self):
        a = accept(self.e,self.anchor,self.key)
        s = step(a["state"],2)
        b = accept(seal(s,2,a["digest"],self.key),a,self.key)
        self.assertTrue(b["state"]["stopped"])
    def test_replay(self):
        a = accept(self.e,self.anchor,self.key)
        with self.assertRaises(ValueError):
            accept(self.e,a,self.key)
    def test_tamper(self):
        e = copy.deepcopy(self.e)
        e["body"]["state"]["pnl"]="0"
        with self.assertRaises(ValueError):
            accept(e,self.anchor,self.key)
    def test_fork(self):
        with self.assertRaises(ValueError):
            accept(seal(self.s,1,"wrong",self.key),self.anchor,self.key)
    def test_latch_bypass(self):
        a = accept(self.e,self.anchor,self.key)
        s = step(a["state"],2)
        s["stopped"]=False
        with self.assertRaises(ValueError):
            accept(seal(s,2,a["digest"],self.key),a,self.key)
