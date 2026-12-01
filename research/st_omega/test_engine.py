import unittest, tempfile
from pathlib import Path
from engine import initial, step, save, load

class Safety(unittest.TestCase):
    def test_limits(self):
        for kw in (dict(notional="50.01"),dict(symbol="ETHUSDT"),dict(notional="NaN"),dict(pnl_delta="Infinity")):
            with self.assertRaises(ValueError):
                step(initial(), 1, **kw)
    def test_latch(self):
        s = step(initial(), 1, "-2", "50")
        self.assertTrue(s["stopped"])
        with self.assertRaises(ValueError):
            step(s, 2, "1", "1")
        self.assertTrue(step(s, 2)["stopped"])
        self.assertFalse(step(s, 86400)["stopped"])
    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"state.json"
            s = step(initial(), 1, "-2")
            save(p,s)
            self.assertEqual(load(p),s)
            with self.assertRaises(ValueError):
                step(load(p),1)
            s["live_armed"]=True
            save(p,s)
            with self.assertRaises(ValueError):
                load(p)
    def test_flags(self):
        s=step(initial(),1)
        self.assertEqual((s["live_armed"],s["dry_run"],s["kill_switch"]),(False,True,True))

if __name__ == "__main__":
    unittest.main()
