import copy,subprocess,sys,unittest
from bootstrap import HERE,advance,cl_core,example,h,verify
class Bootstrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.m=example()
    def test_size_and_exact_quine(self):
        f=HERE/"cl_core.py";b=f.read_bytes()
        self.assertEqual(b.count(b"\n"),1); self.assertLessEqual(len(b),2048)
        self.assertEqual(b,subprocess.check_output([sys.executable,"-IB",str(f)],timeout=3))
    def test_codec_bound_roundtrip(self):
        for b in [b"",b"\0",bytes(range(256)),cl_core.Q()]:self.assertEqual(cl_core.D(cl_core.G(b)),b)
    def test_evidence_not_deployment(self):
        x=advance(self.m,6)
        self.assertEqual([s[1] for s in x[3]],["candidate"]*5+["self_pending"])
    def test_unknown_and_no_solution(self):
        m=copy.deepcopy(self.m);m[1]=["gai","unknown",None];m[2]=["utt","no_solution",None]
        states=[e[1] for e in advance(m,6)[3]]
        self.assertEqual(states,["candidate","unknown","reported_no_solution","blocked","blocked","self_pending"])
    def test_resume_all_boundaries(self):
        full=advance(self.m,6)
        for i in range(7):
            p=advance(self.m,i);a=verify(self.m,cl_core.Q(),p)
            self.assertEqual(advance(self.m,6-i,p,a),full)
    def test_reject_rollback(self):
        p=advance(self.m,2);q=advance(self.m,3)
        with self.assertRaises(ValueError):advance(self.m,3,p,verify(self.m,cl_core.Q(),q))
    def test_reject_self_approval(self):
        x=advance(self.m,6);x[3][-1][1]="approved"
        with self.assertRaises(ValueError):verify(self.m,cl_core.Q(),x)
    def test_excess_and_malformed(self):
        with self.assertRaises(ValueError):advance(self.m,7)
        m=copy.deepcopy(self.m);m[0][2]="file:///private-path"
        with self.assertRaises(ValueError):advance(m,5)
if __name__=="__main__":unittest.main(verbosity=2)
