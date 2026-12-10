import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
import runner, verify
ROOT=Path(__file__).resolve().parent
R=verify.get(ROOT/"fixture.json")
class Tests(unittest.TestCase):
    def test_exact_replay_for_each_split(self):
        whole=runner.run(R,48)
        self.assertEqual(len(whole["events"]),9)
        for i in range(10):
            with self.subTest(i=i):
                p=runner.run(R,i);verify.verify(R,p)
                self.assertEqual(runner.run(R,48-i,p),whole)
        self.assertEqual(verify.verify(R,whole)["tasks"]["blocked"],"blocked")
    def test_budget_state(self):
        self.assertEqual(verify.verify(R,runner.run(R,0))["status"],"BUDGET_PREFIX")
        self.assertEqual(verify.verify(R,runner.run(R,48))["status"],"TERMINAL")
    def test_artifact_rehashed_forgery(self):
        b=runner.run(R,1);e=b["events"][0];e.pop("sha256");e["data"]["terminal"]=5;e["sha256"]=runner.digest(e)
        with self.assertRaises(ValueError): verify.verify(R,b)
    def test_valid_prefix_not_valid_pin(self):
        q=runner.run(R,48); tip=verify.verify(R,q)["tip"]
        verify.verify(R,q,tip)
        with self.assertRaises(ValueError):verify.verify(R,runner.run(R,3),tip)
    def test_dependency_cycle_or_forward_reference(self):
        q=copy.deepcopy(R);q["tasks"][0]["deps"]=["compose"]
        for check in (lambda:runner.run(q,1),lambda:verify.verify(q,runner.run(R,1))):
            with self.assertRaises(ValueError):check()
    def test_registry_no_commands(self):
        q=copy.deepcopy(R);q["tasks"][0]["op"]="unapproved_external_op"
        with self.assertRaises(ValueError):runner.run(q,1)
    def test_registry_field_expansion_denied(self):
        q=copy.deepcopy(R);q["tasks"][0]["network"]=True
        with self.assertRaises(ValueError):runner.run(q,1)
    def test_budget_lifetime(self):
        with self.assertRaises(ValueError):runner.run(R,48,runner.run(R,1))
    def test_retry_and_exhaust(self):
        q=runner.run(R,48)
        for k,status in (("retry",["retry","ok"]),("exhaust",["retry","failed"]),("blocked",[])):
            self.assertEqual([e["outcome"] for e in q["events"] if e["task"]==k],status)
    def test_declarative_extension(self):
        q=copy.deepcopy(R);q["dimensions"].append("resource");q["tasks"][0]["dims"].append("resource")
        self.assertEqual(verify.verify(q,runner.run(q,1))["steps"],1)
    def test_distinct_model_results(self):
        q=runner.run(R,5); e=q["events"][2]["data"]; self.assertNotEqual(e["model_x"],e["model_y"])
        self.assertTrue(q["events"][4]["data"]["two_cycle_only"])
    def test_oversized_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"b.json"
            for raw in (b"x"*65537,b'{"x":1,"x":2}'):
                f.write_bytes(raw)
                for get in [runner.read,verify.get]:
                    with self.assertRaises(ValueError):get(f)
    def test_cli_process_boundary_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);a=d/"a";b=d/"b";full=d/"full"
            cli=[sys.executable,"-IB",str(ROOT/"runner.py"),str(ROOT/"fixture.json")]
            for ar in ([3,a],[45,b,a],[48,full]):subprocess.run(cli+list(map(str,ar)),check=True,capture_output=True,timeout=3)
            self.assertEqual(b.read_bytes(),full.read_bytes())
            before=b.read_bytes()
            self.assertNotEqual(subprocess.run(cli+["1",str(b)],capture_output=True,timeout=3).returncode,0)
            self.assertEqual(before,b.read_bytes())
if __name__=="__main__":unittest.main(verbosity=2)
