import unittest
from cl_st06 import D, gate, metrics, sample3, bounds, loss, WEIGHTS


class CosmicLove(unittest.TestCase):
    def test_vetoes(self):
        flags = dict(paper=True, leverage=False, withdrawal=False,
                     manipulation=False, human_stop=False)
        for key in flags:
            for bad in (not flags[key], None, 0):
                with self.assertRaises(ValueError):
                    gate("hold", **{**flags,key:bad})
        with self.assertRaises(ValueError):
            gate("custom", **flags)

    def test_no_imputation(self):
        cash = metrics(sample3(),"cash")
        with self.assertRaises(ValueError):
            loss(cash)
        self.assertEqual(bounds(cash), (D(-1).exp(),D(1)))

    def test_monotonic(self):
        for i in range(6):
            v = [D(0)]*6
            v[i] = D(1)
            self.assertEqual(loss(v), WEIGHTS[i] if i<5 else -WEIGHTS[i])

    def test_invalid(self):
        for x in (D("NaN"),D("Infinity"),D(-1)):
            with self.assertRaises(ValueError):
                loss((x,)*6)
            with self.assertRaises(ValueError):
                loss((D(0),)*6,(x,)*6)

    def test_historical(self):
        rows = sample3()
        for name in ("hold","ma5_20"):
            v = metrics(rows,name)
            self.assertTrue(all(x>0 for x in v[:4]))
            lo, hi = bounds(v)
            self.assertLess(lo, hi)
            self.assertLess(hi, D(1))
