"""Independent oracle for the finite controller; no real orders or accounts."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import unittest
from cl_trader_st07 import machine as m

ROUTES = """
INITIALIZE TRUE RESTORE
RESTORE VALID_CHECKPOINT DISCOVER
RESTORE FIRST_RUN DISCOVER
RESTORE CORRUPTED SUSPEND
DISCOVER SOURCES_FOUND READ
READ VERIFIED ENCODE
ENCODE REVERSIBLE ENUMERATE
ENUMERATE SAFE_CANDIDATE SIMULATE
SIMULATE COMPLETED EVALUATE
EVALUATE RESULT REFLECT
REFLECT COUNTEREXAMPLE REPAIR
REFLECT NO_KNOWN_DEFECT VERIFY
REPAIR SAFE_REVISION VERIFY
VERIFY PASS CERTIFY
VERIFY FAIL REPAIR
CERTIFY VALID CHECKPOINT
CHECKPOINT SAVED REPORT
REPORT CONTINUE DISCOVER
"""
H = "f"*64
BASE = Path(__file__).parent
SH = BASE / "core_st05.sh"


def pin(x):
    return sha256(json.dumps(x, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def cli(*args, data=b""):
    return subprocess.run(["/bin/sh", str(SH), *args], input=data, capture_output=True,
                          check=True, timeout=4).stdout


class Controller(unittest.TestCase):
    def test_table_exhaustive(self):
        rows = {(a,b):c for a,b,c in (s.split() for s in ROUTES.strip().splitlines())}
        self.assertEqual(len(rows), 18)
        for q in m.STATES:
            for e in set(e for q,e in rows) | {"UNDEFINED"}:
                self.assertEqual(m.next_state(q,e,10,True),
                                 q if q in {"HALT","SUSPEND"} else rows.get((q,e),"SUSPEND"), (q,e))

    def test_priority(self):
        for q in m.STATES - {"HALT","SUSPEND"}:
            for n in (0,1):
                for e in ("HUMAN_STOP","SAFETY_VIOLATION"):
                    self.assertEqual(m.next_state(q,e,n),"HALT")
                self.assertEqual(m.next_state(q,"AUTHORIZATION_REQUIRED",n),"SUSPEND")
        a=m.genesis(H,H,3)
        b=m.advance(a,"BUDGET_EXHAUSTED")
        self.assertEqual((b["remaining"],b["research_state"]),(0,"CHECKPOINT"))
        self.assertEqual(m.advance(b,"SAVED",H)["research_state"],"SUSPEND")
        self.assertEqual(m.advance(b,"HUMAN_STOP")["research_state"],"HALT")

    def test_independent_receipt_and_replay(self):
        events="TRUE FIRST_RUN SOURCES_FOUND VERIFIED REVERSIBLE SAFE_CANDIDATE COMPLETED RESULT COUNTEREXAMPLE SAFE_REVISION PASS VALID SAVED".split()
        expected="RESTORE DISCOVER READ ENCODE ENUMERATE SIMULATE EVALUATE REFLECT REPAIR VERIFY CERTIFY CHECKPOINT REPORT".split()
        chain=[m.genesis(H,H,30)]
        receipts=set()
        for e,want in zip(events,expected):
            prior=chain[-1]
            if e in {"PASS","VALID","SAVED"}:
                self.assertEqual(m.advance(prior,e,H)["research_state"],"SUSPEND")
                receipts.add(pin([pin(prior),e,H]))
            chain.append(m.advance(prior,e,H,trusted_receipts=receipts))
            self.assertEqual(chain[-1]["research_state"],want)
        self.assertEqual(chain[-1]["verified_results"],[H])
        self.assertEqual(chain[-1]["counterexamples"],[H])
        origin,head=pin(chain[0]),pin(chain[-1])
        def restore(c, h=head, r=receipts):
            return m.restore_chain(c,genesis_pin=origin,head_pin=h,trusted_receipts=r)
        self.assertEqual(restore(chain),chain[-1])
        for ch,h,rs in ((chain[:-1],head,receipts),(chain,head,set()),(chain[:2]+chain[3:],head,receipts)):
            with self.assertRaises(ValueError): restore(ch,h,rs)
        for k,value in (("authorization_scope",["live"]),("remaining",128),("program_digest","0"*64),
                        ("research_state","SIMULATE"),("parent_digest","0"*64)):
            bad=copy.deepcopy(chain)
            bad[-1][k]=value
            # Fresh checksum alone does not authorize new facts/transitions.
            with self.assertRaises(ValueError): restore(bad,pin(bad[-1]))

    def test_unknown_and_empty_are_distinct(self):
        s=m.genesis(H,H,12)
        for e in "TRUE FIRST_RUN SOURCES_FOUND VERIFIED REVERSIBLE".split():
            s=m.advance(s,e)
        for e,label in [("UNKNOWN_ETHICS","ABSTAIN"),("NO_SAFE_CANDIDATE","HOLD_CASH")]:
            nxt=m.advance(s,e)
            self.assertEqual(nxt["research_state"],"SUSPEND")
            self.assertEqual(nxt["unresolved_questions"][-1],label)
            with self.assertRaises(ValueError): m.advance(nxt,"CONTINUE")

    def test_pinned_shell_and_codec(self):
        src=SH.read_bytes()
        self.assertEqual(sha256(src).hexdigest(),"94d7f45b1e552d7b26ca7fae4885a91004335642b001a2a6d1c09d631f07e9d8")
        self.assertTrue(src.isascii())
        self.assertEqual((len(src),src.count(b"\n")),(1240,1))
        self.assertEqual(cli(),src)
        for sample in [b"",bytes(range(256)),b"\x00\xff\x00", "愛".encode(),src]:
            n=1
            for b in sample: n=n*257+b+1
            self.assertEqual(int(cli("encode",data=sample),16),n)
            self.assertEqual(cli("decode",hex(n)),sample)

    def test_static_offline_imports(self):
        import ast
        tree=ast.parse((BASE/"cl_trader_st07"/"machine.py").read_bytes())
        used={a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names}
        used.update(n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom))
        self.assertEqual(used,{"hashlib","json","re"})


if __name__ == "__main__":
    unittest.main()
