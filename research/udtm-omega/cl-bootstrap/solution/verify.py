"""Independent finite cardinality oracle; exercises the CLI, not its internals."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
CORE = ROOT / "core.py"
B = CORE.read_bytes()

def compact(item):
    return json.dumps(item, sort_keys=True, separators=(",", ":")).encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def expected(table, n):
    domain = range(n)
    wins = list(filter(lambda i: table[i] == "1", domain))
    open_cases = list(filter(lambda i: table[i] == "?", domain))
    low, high = len(wins), len(wins) + len(open_cases) + len(table) - n
    exact = low if low == high else None
    if exact is None:
        status = "unknown" if n == len(table) else "incomplete"
    elif exact == 0:
        status = "no_solution"
    elif exact == 1:
        status = "unique"
    else:
        status = "multiple"
    key = digest(compact(["CL-S-v1", digest(B), table]))
    checkpoint = [key, n, wins, open_cases]
    return dict(checkpoint=checkpoint, sha256=digest(compact(checkpoint)), status=status,
                lower=low, upper=high, exact=exact)

class IndependentOracle(unittest.TestCase):
    def cli(self, query=None):
        return subprocess.run([sys.executable, "-I", str(CORE)] + ([] if query is None else ["scan"]),
                              input=None if query is None else query, capture_output=True, timeout=2)

    def check_query(self, query):
        run = self.cli(compact(query))
        self.assertEqual(run.returncode, 0, run.stderr.decode())
        return json.loads(run.stdout)

    def test_quine_and_fixed_digest(self):
        self.assertLessEqual(len(B), 2048)
        self.assertEqual(B.count(b"\n"), 1)
        self.assertEqual(self.cli().stdout, B)
        self.assertEqual((ROOT / "core.sha256").read_text().strip(), digest(B))

    def test_exhaustive_truth_tables_and_all_frontiers(self):
        for size in range(4):
            for chars in itertools.product("01?", repeat=size):
                table = "".join(chars)
                for n in range(size + 1):
                    with self.subTest(table=table, n=n):
                        self.assertEqual(self.check_query(dict(table=table,budget=n)),expected(table,n))

    def test_resume_equivalence_and_zero_slice(self):
        table = "010110?000"
        for n in range(len(table) + 1):
            first = expected(table, n)
            args = dict(table=table, resume=first["checkpoint"], trusted=first["sha256"])
            self.assertEqual(self.check_query(dict(args, budget=0)), first)
            self.assertEqual(self.check_query(dict(args, budget=256)), expected(table, len(table)))

    def test_wrong_anchor_rollback_cross_problem_and_forged_payload(self):
        table = "01011"
        old, latest = expected(table, 2), expected(table, 4)
        forged = [*latest["checkpoint"][:2], [0], []]
        cases = [(table, old["checkpoint"], latest["sha256"]),
                 ("11011", latest["checkpoint"], latest["sha256"]),
                 (table, forged, digest(compact(forged))),
                 (table, latest["checkpoint"], "0" * 64)]
        for t, ck, h in cases:
            self.assertNotEqual(self.cli(compact(dict(table=t,budget=1,resume=ck,trusted=h))).returncode, 0)

    def test_unfinished_is_not_no_solution_or_unique(self):
        self.assertEqual(self.check_query(dict(table="01",budget=1))["status"], "incomplete")
        self.assertEqual(self.check_query(dict(table="11",budget=1))["status"], "incomplete")
        answer = self.check_query(dict(table="1?",budget=2))
        self.assertEqual((answer["status"], answer["lower"], answer["upper"]), ("unknown", 1, 2))

    def test_meta_question_is_data_not_self_approval(self):
        # Outer question: which finite subproblems have exactly one solution?
        cases = ["", "010", "100", "101", "?"]
        solved = [expected(t, len(t)) for t in cases]
        table = "".join("?" if x["exact"] is None else str(int(x["exact"] == 1)) for x in solved)
        answer = self.check_query(dict(table=table,budget=5))
        self.assertEqual(answer, expected("0110?", 5))
        self.assertEqual(answer["checkpoint"][2], [1, 2])
        self.assertNotIn("approval", answer)

    def test_max_cardinality_and_malformed_requests(self):
        self.assertEqual(self.check_query(dict(table="1"*256,budget=256))["exact"], 256)
        for raw in [b'{"table":"1","budget":1,"budget":2}', b'{"table":"1","budget":true}',
                    b'{"table":"1","budget":0,"resume":null}', b'{"table":"x","budget":0}',
                    compact(dict(table="0"*257,budget=1)),b" "*65537]:
            self.assertNotEqual(self.cli(raw).returncode, 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
