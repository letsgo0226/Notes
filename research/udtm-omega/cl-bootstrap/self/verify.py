"""Independent decoder, stepper and trace replay for offline research."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

D = Path(__file__).resolve().parent
P = D / "core.sh"
B = P.read_bytes()

def digest(b):
    return hashlib.sha256(b).hexdigest()

def enc(x):
    return json.dumps(x, separators=(",", ":")).encode()

def h(x):
    return digest(enc(x))

def pair(x, y):
    return sum(range(1, x + y + 1)) + y

def unpack(z):
    diagonal, base = 0, 0
    while base + diagonal + 1 <= z:
        diagonal += 1
        base += diagonal
    return diagonal - (z - base), z - base

def decode(code):
    if code == 0:
        return []
    instruction, tail = unpack(code - 1)
    return [instruction] + decode(tail)

def run(code, value, fuel):
    program = [(*unpack(i >> 1), i & 1) for i in decode(code)]
    registers = [0] * (1 + max((op[0] for op in program), default=0))
    registers[0] = value
    cursor = 0
    while cursor < len(program):
        if fuel == 0:
            return None
        fuel -= 1
        register, jump, decrement = program[cursor]
        if decrement and registers[register] == 0:
            cursor = jump
            continue
        registers[register] += 1 - 2 * decrement
        cursor += 1
    return registers[0]

def oracle(frontier):
    source = digest(B)
    chain = h(["CL-SB1", source])
    counts = [0, 0, 0, 0]
    sequence = ((k, d-k) for d in range(frontier+1) for k in range(d, -1, -1))
    for i, (g,f) in zip(range(frontier), sequence):
        results = [run(g,x,f) for x in range(5)]
        marks = [None if a is None else a == j for j,a in enumerate(results, 1)]
        mark = 1 if False in marks else 2 if all(marks) else 0
        fixed = [k for k,v in enumerate(results) if k == v]
        counts[mark] += 1
        counts[3] += int(len(fixed) != 0)
        chain = h([chain,i,g,f,results,mark,fixed])
    r = [source,frontier,chain,counts]
    return [r,h(r),"pending_review"]

def cli(args=(), raw=None):
    return subprocess.run(["sh",str(P),*args],input=raw,capture_output=True,timeout=3)

class Review(unittest.TestCase):
    def start(self, steps, **kwargs):
        q = cli(["search"], enc(dict(steps=steps,**kwargs)))
        self.assertEqual(q.returncode,0,q.stderr.decode())
        return json.loads(q.stdout)

    def test_source_fixed_point_and_godel_inverse(self):
        self.assertLessEqual(len(B),2048)
        self.assertEqual(B.count(b"\n"),1)
        self.assertEqual(cli().stdout,B)
        g = int(cli(["self"]).stdout,16)
        self.assertEqual(g.to_bytes((g.bit_length()+7)//8,"big"),b"\1"+B)
        self.assertEqual((D/"core.sha256").read_text().strip(),digest(B))

    def test_program_godel_bijection_and_fair_pairs(self):
        for n in range(512):
            a = decode(n)
            encoded = 0
            for i in reversed(a):
                encoded = 1 + pair(i,encoded)
            self.assertEqual(encoded,n)
            g,f = unpack(n)
            self.assertEqual(pair(g,f),n)
        self.assertEqual(len({unpack(n) for n in range(512)}),512)

    def test_harness_agrees_with_independent_replay(self):
        for n in (0,1,2,3,17,71,128):
            self.assertEqual(self.start(n),oracle(n))
        counts = self.start(128)[0][3]
        self.assertTrue(all(counts))

    def test_all_small_resume_boundaries(self):
        for n in range(13):
            p, a, _ = self.start(n)
            resumed = self.start(12-n, resume=p, trusted=a)
            self.assertEqual(resumed,oracle(12))

    def test_reject_wrong_anchor_rollback_and_malformed(self):
        p,a,_ = self.start(12)
        old,_,_ = self.start(3)
        bad = [*p[:2], "0"*64,p[3]]
        inputs = [dict(steps=2,resume=old,trusted=a),dict(steps=2,resume=bad,trusted=a),
                  dict(steps=2,resume=p,trusted="0"*64),dict(steps=129),dict(steps=True)]
        for r in [*(enc(v) for v in inputs),b'{"steps":1,"steps":2}',b' '*2049]:
            self.assertNotEqual(cli(["search"], r).returncode,0)

    def test_counterexamples_and_cl_s_fixed_point_bridge(self):
        self.assertEqual([run(0,x,5) for x in range(5)],list(range(5)))
        self.assertEqual([run(1,x,5) for x in range(5)],list(range(1,6)))
        self.assertIsNone(run(2,0,100))
        # "g=1" passes a finite successor test but is not thereby universal.
        core = D.parent/"solution"/"core.py"
        for g, expected in ((0,5),(1,0),(2,None)):
            results = [run(g,x,5) for x in range(5)]
            table = "".join("?" if v is None else str(int(v==j)) for j,v in enumerate(results))
            q = subprocess.run([sys.executable,"-I",str(core),"scan"],
                               input=enc(dict(table=table,budget=5)),capture_output=True,check=True,timeout=2)
            self.assertEqual(json.loads(q.stdout)["exact"],expected)

    def test_unseen_counterexample_to_finite_fit(self):
        # Up to five decrements; scratch register counts completed decrements.
        prog = []
        for _ in range(5):
            prog += [2*pair(0,10)+1,2*pair(1,0)]
        # PCs 10..14: restore x from scratch, then add one and halt.
        prog += [2*pair(1,14)+1,0,2*pair(2,10)+1,0,0]
        # At 5 and above the value is restored, so make the fifth falling-through
        # path jump to halt with R0=0, before restoration.
        prog[9] = 2*pair(2,15)+1
        self.assertEqual([step_program(prog,x,100) for x in range(5)],list(range(1,6)))
        self.assertNotEqual(step_program(prog,5,100),6)

def step_program(prog,x,fuel):
    # Direct stepper for explicit long counterexamples; avoids constructing
    # a very large integer from a long nested Cantor pairing in this test.
    registers = [x,0,0]
    pc = 0
    for _ in range(fuel):
        if pc >= len(prog): return registers[0]
        op = prog[pc]
        r,j = unpack(op//2)
        if op & 1 and registers[r]==0:
            pc=j
        else:
            registers[r]+= -1 if op&1 else 1
            pc+=1
    return registers[0] if pc>=len(prog) else None

def full_replay():
    r = None
    for _ in range(64):
        q = {"steps":128} if r is None else {"steps":128,"resume":r[0],"trusted":r[1]}
        proc = cli(["search"],enc(q))
        proc.check_returncode()
        r = json.loads(proc.stdout)
    if r != oracle(8192):
        raise ValueError("full replay differs from independent oracle")
    keys = ("unknown_pairs","refuted_pairs","finite_fit_pairs","observed_fixed_point_pairs")
    evidence = dict(frontier=r[0][1],source_sha256=r[0][0],chain_sha256=r[0][2],
                    checkpoint_sha256=r[1],counts=dict(zip(keys,r[0][3])),
                    admission=r[2],universal_candidate="unproven")
    if evidence != json.loads((D/"offline-replay.json").read_bytes()):
        raise ValueError("saved evidence differs from full replay")
    print(json.dumps(evidence))

if __name__=="__main__":
    if sys.argv[1:] == ["--full-replay"]:
        full_replay()
    else:
        unittest.main(verbosity=2)
