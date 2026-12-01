import tempfile, unittest
from pathlib import Path
from engine import initial, step
from continuity import seal
from anchor import initialize, read, advance

class Anchor(unittest.TestCase):
    def test_reopen_and_replay(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"anchor.db"
            key = b"synthetic-test-only-key-not-secret"
            g = dict(sequence=0,digest="genesis",state=initial())
            initialize(p,g)
            e = seal(step(initial(),1,"-2","50"),1,"genesis",key)
            a = advance(p,e,key)
            self.assertEqual(read(p),a)
            with self.assertRaises(ValueError):
                advance(p,e,key)
            self.assertEqual(read(p),a)
            s = step(a["state"],2)
            b = advance(p,seal(s,2,a["digest"],key),key)
            self.assertEqual(read(p),b)
            self.assertTrue(b["state"]["stopped"])
    def test_missing_fails_closed(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"missing.db"
            with self.assertRaises(sqlite3.OperationalError):
                read(p)
            self.assertFalse(p.exists())
