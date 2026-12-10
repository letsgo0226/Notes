import copy,itertools,subprocess,sys,unittest
import ff_core as c
from pathlib import Path
from fieldctl import advance
from verify_field import verify
class Field(unittest.TestCase):
    def test_quine_and_codec(self):
        f=Path(__file__).with_name("ff_core.py");b=f.read_bytes()
        self.assertEqual(b.count(b"\n"),1);self.assertLessEqual(len(b),2048)
        self.assertEqual(b,subprocess.check_output([sys.executable,"-IB",str(f)],timeout=3))
        for x in (b"",b"\0",bytes(range(256)),b):
            self.assertEqual(c.D(c.G(x)),x)
    def test_exhaustive(self):
        t=list(itertools.product(range(3),repeat=3))
        for a,b in itertools.product(t,repeat=2):
            p=dict(n=3,ops=[list(a),list(b)])
            x=advance(p,3);self.assertEqual(verify(p,x)["generation"],3)
    def test_identity_and_noncommutative(self):
        a,b=[1,0,2],[0,2,1]
        self.assertNotEqual(advance(dict(n=3,ops=[a,b]),3)[3],advance(dict(n=3,ops=[b,a]),3)[3])
        self.assertEqual(advance(dict(n=3,ops=[]),3)[3],[["solutions",[i]] for i in range(3)])
    def test_associativity_and_non_surjection(self):
        p=dict(n=3,ops=[[1,0,1],[1,2,0],[1,1,2]])
        a,b,g=p["ops"];f=[b[a[x]] for x in range(3)]
        self.assertEqual(advance(p,3)[3],advance(dict(n=3,ops=[f,g]),3)[3])
        self.assertIn(["no_solution_finite_domain",[]],advance(p,3)[3])
    def test_all_prefixes(self):
        p=dict(n=4,ops=[[0,0,1,2]])
        x=advance(p,4)
        self.assertEqual(x[3][0],["solutions",[0,1]])
        for k in range(5):
            y=advance(p,k)
            self.assertEqual(x,advance(p,4-k,y,verify(p,y)))
            if k<4:self.assertTrue(all(x[0]=="partial" for x in y[3]))
    def test_old_prefix_and_forgery(self):
        p=dict(n=3,ops=[[0,0,0]])
        y=advance(p,2);z=advance(p,1)
        with self.assertRaises(ValueError):advance(p,1,z,verify(p,y))
        y[3][0][1].reverse()
        with self.assertRaises(ValueError):verify(p,y)
    def test_self_never_ratifies(self):
        p=dict(n=1,ops=[]);out=advance(p,1);out[-1]="approved"
        with self.assertRaises(ValueError):verify(p,out)
    def test_bounds(self):
        for p in (dict(n=True,ops=[]),dict(n=17,ops=[]),dict(n=2,ops=[[0,5]])):
            with self.assertRaises(ValueError):advance(p,1)
        with self.assertRaises(ValueError):advance(dict(n=2,ops=[]),3)
if __name__=="__main__":unittest.main(verbosity=2)
