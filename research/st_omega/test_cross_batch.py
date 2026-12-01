"""Offline simulation of independent batches; external anchor is a test fixture."""
import multiprocessing as mp
import shutil
import tempfile
import unittest
from pathlib import Path
from anchor import initialize, read, advance
from continuity import seal
from engine import initial, step

KEY = b"synthetic-test-only-key-not-secret"

def worker(path, envelope, queue):
    try:
        queue.put(("ok", advance(path, envelope, KEY)))
    except ValueError:
        queue.put(("rejected", None))

def verify_external(path, expected):
    actual = read(path)
    if actual != expected:
        raise ValueError("snapshot differs from independently retained anchor")
    return actual

class CrossBatch(unittest.TestCase):
    def test_independent_processes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"anchor.db"
            old = Path(d)/"old.db"
            g = dict(sequence=0,digest="genesis",state=initial())
            initialize(p,g)
            shutil.copyfile(p,old)
            e = seal(step(initial(),1,"-2","50"),1,"genesis",KEY)
            ctx = mp.get_context("spawn")
            q = ctx.Queue()
            workers = [ctx.Process(target=worker,args=(p,e,q)) for _ in range(2)]
            for w in workers:
                w.start()
            try:
                results = [q.get(timeout=15) for _ in workers]
                for w in workers:
                    w.join(15)
                    self.assertEqual(w.exitcode,0)
                self.assertEqual(sorted(r[0] for r in results),["ok","rejected"])
                trusted = next(r[1] for r in results if r[0]=="ok")
                self.assertTrue(verify_external(p,trusted)["state"]["stopped"])
                s = step(trusted["state"],2)
                e2 = seal(s,2,trusted["digest"],KEY)
                w = ctx.Process(target=worker,args=(p,e2,q))
                workers.append(w)
                w.start()
                status, latest = q.get(timeout=15)
                w.join(15)
                self.assertEqual(w.exitcode,0)
                self.assertEqual(status,"ok")
                self.assertTrue(verify_external(p,latest)["state"]["stopped"])
                shutil.copyfile(old,p)
                with self.assertRaises(ValueError):
                    verify_external(p,latest)
            finally:
                for w in workers:
                    if w.is_alive():
                        w.terminate()
                    w.join()
                q.close()
                q.join_thread()
