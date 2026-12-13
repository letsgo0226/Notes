import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from forward_st04 import observe
from test_forward_st04 import bars
from audit_st05 import CORE, vm, audit, verify


class Audit(unittest.TestCase):
    def test_core(self):
        src = CORE.read_bytes()
        self.assertTrue(src.isascii() and len(src)<=2048 and src.count(b"\n")==1)
        self.assertEqual(vm(), src)
        self.assertEqual(vm("decode",vm("self").strip()),src)

    def test_machine(self):
        verify([1,2],False)
        for seq in ([2],[1,1],[1,2,2]):
            with self.assertRaises(ValueError):
                verify(seq,True)

    def test_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"pilot.db"
            observe(path,bars(0),1200000,True)
            observe(path,bars(1),1260000)
            snapshot = path.read_bytes()
            r = audit(path)
            self.assertEqual(snapshot,path.read_bytes())
            self.assertEqual(r["withdrawable"],0)
            self.assertEqual(Decimal(r["models"]["hold"]["unrealized"]),Decimal("-0.03001"))

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"pilot.db"
            for start in range(4):
                data = bars(start)
                for row in data:
                    if row[0] == 19*60000:
                        row[4] = "51000"
                    if row[0] == 20*60000:
                        row[4] = "49000"
                observe(path,data,(20+start)*60000,start==0)
            result = audit(path)["models"]["ma"]
            self.assertEqual(result["fills"],2)
            self.assertEqual(Decimal(result["realized"]),Decimal("0.3406002"))
            self.assertEqual(Decimal(result["unrealized"]),0)
