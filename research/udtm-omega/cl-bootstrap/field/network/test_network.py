from copy import deepcopy
import json,subprocess,sys,unittest
from audit_network import HERE,audit,c,h,load
sys.path.insert(0,str(HERE.parent))
from fieldctl import advance
from verify_field import verify as verify_field

FIX=load(HERE.parent/"fixture.json")
POLICY=[["a","b","c"],[["a","b"],["b","c"],["c","a"]],4,h(FIX),"cl-ff-reviewed-fixture"]
PIN=load(HERE/"reviewed-policy-sha256.json")
GEN=["a",0,h(["genesis",PIN])]
TIPS=load(HERE/"reviewed-fixture-tips.json")
CORE=HERE/"net_core.py"

def step(state,dst,end,policy=POLICY,previous=None):
    envelope=[state[0],dst,policy[4],state[1],end,h(state)]
    raw=subprocess.check_output([sys.executable,"-IB",str(CORE),"step"],input=c([policy,state,envelope]),stderr=subprocess.DEVNULL,timeout=2)
    checkpoint=advance(FIX,end-state[1],previous,verify_field(FIX,previous) if previous is not None else None)
    return [envelope,json.loads(raw),[row[1] for row in checkpoint[3]]],checkpoint

class Network(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first,cls.checkpoint=step(GEN,"b",2)
        cls.last,cls.final=step(cls.first[1],"c",4,previous=cls.checkpoint)
        cls.log=[cls.first,cls.last]
    def verify(self,log,tip=None,policy=POLICY,fixture=FIX):
        return audit(log,TIPS["terminal"] if tip is None else tip,policy,fixture,PIN)
    def test_quine(self):
        data=CORE.read_bytes()
        self.assertLessEqual(len(data),2048)
        self.assertEqual(data.count(b"\n"),1)
        self.assertEqual(subprocess.check_output([sys.executable,"-IB",str(CORE)],timeout=2),data)
    def test_three_nodes_and_multisolution(self):
        got=self.verify(self.log)
        self.assertEqual(got["status"],"complete_finite_fixture")
        self.assertEqual(got["solutions"],[[],[0,1,2],[3],[]])
    def test_saved_receipt_resume_matches_direct_transition_chain(self):
        saved=json.loads(c(self.first))
        self.assertEqual(self.verify([saved],TIPS["prefix"])["status"],"partial")
        continued, full=step(saved[1],"c",4,previous=json.loads(c(self.checkpoint)))
        self.assertEqual(continued,self.last)
        self.assertEqual(c(full),c(advance(FIX,4)))
        self.assertEqual(full[-1],"self_pending")
        self.assertEqual(self.verify([saved,continued]),self.verify(self.log))
    def test_unconsented_or_unknown_node(self):
        for dst in ("c","a","d"):
            with self.assertRaises(subprocess.CalledProcessError):
                step(GEN,dst,2)
    def test_tampering_and_wrong_bindings(self):
        for col,value in [(0,"c"),(2,"other"),(3,True),(4,3),(5,"0"*64)]:
            edited=deepcopy(self.log)
            edited[0][0][col]=value
            with self.assertRaises(ValueError):self.verify(edited)
        edited=deepcopy(self.log)
        edited[1][2][1]=[0]
        with self.assertRaises(ValueError):self.verify(edited)
        with self.assertRaises(ValueError):self.verify(self.log,fixture={"n":4,"ops":[]})
    def test_rollback_reordering_and_duplicate(self):
        for log in ([self.first],[self.last,self.first],[self.first,self.last,self.last]):
            with self.assertRaises(ValueError):self.verify(log)
    def test_old_valid_prefix_is_not_trusted_latest(self):
        self.assertEqual(h(self.first[1]),TIPS["prefix"])
        self.assertEqual(h(self.last[1]),TIPS["terminal"])
        with self.assertRaises(ValueError):self.verify([self.first])
        with self.assertRaises(ValueError):self.verify(self.log,TIPS["prefix"])
    def test_policy_and_budget(self):
        edited=deepcopy(POLICY)
        edited[1].append(["a","c"])
        with self.assertRaises(ValueError):self.verify(self.log,policy=edited)
        for end in (0,3,True):
            with self.assertRaises(subprocess.CalledProcessError):step(GEN,"b",end)
    def test_independent_agreement_over_every_finite_partition(self):
        for parts in [(1,1,1,1),(1,1,2),(1,2,1),(2,1,1),(2,2)]:
            state=GEN
            end=0
            records=[]
            previous=None
            for width in parts:
                end+=width
                dst={"a":"b","b":"c","c":"a"}[state[0]]
                record,previous=step(state,dst,end,previous=previous)
                records.append(record)
                state=record[1]
            self.assertEqual(self.verify(records,h(state))["solutions"],self.verify(self.log)["solutions"])
if __name__=="__main__":unittest.main(verbosity=2)
