import copy,unittest
from transform import transform
from verify_transform import check,sha
class UTT(unittest.TestCase):
    def spec(self,n,op,a):return dict(schema=1,width=n,predicate=op,parameter=a,example="1"*n)
    def test_exhaustive(self):
        for n in range(1,5):
            for op,k in (("count_ge",n+1),("parity",2),("bit",n)):
                for a in range(k):
                    s=self.spec(n,op,a)
                    self.assertEqual(check(s,transform(s))["cases"],2**(n+2)+1)
    def test_semantic_trap(self):
        s=self.spec(4,"count_ge",2);p=transform(s)
        other=[r for r in p["machine"][2] if r[:2]==["q1111","_"]][0]
        other[3]="0";p["machine_sha256"]=sha(p["machine"])
        with self.assertRaises(ValueError):check(s,p)
    def test_mutated_admission(self):
        s=self.spec(2,"parity",1);p=transform(s);p["admission"]="approved"
        with self.assertRaises(ValueError):check(s,p)
    def test_malformed_and_unbounded_spec(self):
        for s in (self.spec(5,"count_ge",1),self.spec(4,"python",0),self.spec(4,"bit",True)):
            with self.assertRaises(ValueError):transform(s)
    def test_wrong_spec_binding(self):
        s=self.spec(3,"parity",0);p=transform(s)
        with self.assertRaises(ValueError):check(self.spec(3,"parity",1),p)
if __name__=="__main__":unittest.main(verbosity=2)
