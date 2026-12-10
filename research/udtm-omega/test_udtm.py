import copy,itertools,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from core import V,R,G,D
from runner import ROOT,approved,batch,read,run_unit
from verify import audit,sha
class UDTM(unittest.TestCase):
    def test_quine(self):
        f=ROOT/"core.py";b=f.read_bytes()
        self.assertLessEqual(len(b),2048);self.assertEqual(b.count(b"\n"),1)
        self.assertEqual(subprocess.check_output([sys.executable,"-IB",str(f)],timeout=3),b)
    def test_codec(self):
        for b in (b"",b"\0",bytes(range(256)),bytes(range(255,-1,-1))):self.assertEqual(D(G(b)),b)
    def test_units(self):
        self.assertEqual(batch()["status"],{x:"halt" for x in approved()})
    def test_resume(self):
        for k,d in approved().items():
            whole=run_unit(k,d["max_steps"])
            for i in range(d["max_steps"]+1):
                c=run_unit(k,i)
                self.assertEqual(whole,run_unit(k,d["max_steps"]-i,c,sha(c)))
    def test_require_external_pin(self):
        c=run_unit("umms-time",2)
        with self.assertRaises(ValueError):run_unit("umms-time",2,c)
        with self.assertRaises(ValueError):run_unit("umms-time",3,run_unit("umms-time",1),sha(c))
    def test_cross_unit(self):
        c=run_unit("dora-support",1)
        with self.assertRaises(ValueError):run_unit("umms-time",1,c,sha(c))
    def test_forged_rehashed_config(self):
        c=run_unit("umms-time",1);c["config"][1]=2
        with self.assertRaises(ValueError):run_unit("umms-time",2,c,sha(c))
    def test_budget_not_halt(self):
        m=["s","",[["s","_","s","_",1]]]
        self.assertEqual(R(m,512)[:3],["s",512,512]);self.assertEqual(R(m,512)[-1],"budget")
        with self.assertRaises(ValueError):R(m,513)
    def test_reject_nondeterminism_or_wrong_type(self):
        row=["s","_","s","_",1]
        for rows in ([row,row],[row[:-1]+[True]]):
            with self.assertRaises(ValueError):V(["s","",rows])
    def test_invalid_files(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"x";p.write_bytes(b"x"*65537)
            with self.assertRaises(ValueError):read(p)
            p.write_bytes(b'{"x":1,"x":2}')
            with self.assertRaises(ValueError):read(p)
            p.unlink();os.mkfifo(p)
            with self.assertRaises(ValueError):read(p)
    def test_unknown_unit(self):
        for s in ("../example","not-reviewed"):
            with self.assertRaises(ValueError):run_unit(s,1)
    def test_failure_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/"units").mkdir()
            (root/"admission.json").write_bytes((ROOT/"admission.json").read_bytes())
            for p in (ROOT/"units").glob("*.json"):
                dest=root/"units"/p.name;dest.write_bytes(b"null" if p.stem=="udtm-gate" else p.read_bytes())
            states=batch(root)["status"]
            self.assertEqual(states["udtm-gate"],"rejected")
            self.assertEqual(states["gai-retry"],"blocked")
            self.assertEqual(states["dora-support"],"halt")
    def test_dora_finite_semantics(self):
        m=read(ROOT/"units/dora-support.json")
        for s in range(7):
            v=[m[0],"1"*s,m[2]]
            self.assertEqual(len(R(v,16)[3]),max(s-2,0))
    def test_gate_and_models(self):
        m=read(ROOT/"units/udtm-gate.json")
        for x in itertools.product("01",repeat=3):
            c=R([m[0],"".join(x),m[2]],8)
            self.assertEqual(c[0],"pass" if x==("1","1","1") else "deny")
        self.assertEqual(run_unit("umms-time",8)["config"][3],[[0,"1"],[1,"1"],[2,"1"],[3,"1"]])
        self.assertEqual(run_unit("gai-retry",5)["config"][:3],["done",2,3])
if __name__=="__main__":unittest.main(verbosity=2)
