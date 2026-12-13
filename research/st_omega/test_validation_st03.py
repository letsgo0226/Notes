import unittest
from validation_st03 import sample3, simulate, run, D


class Validation(unittest.TestCase):
    def test_parity(self):
        for rows in (sample3(), sample3()[:385], sample3()[365:750], sample3()[730:]):
            base = run(rows)
            net, dd, exits, _ = simulate(rows, False)
            self.assertEqual((net, dd, len(exits)), (base["net"], base["drawdown_pct"], base["trades"]))

    def test_gap_and_lock(self):
        rows = [(i*86400000, D(50000), D(50000+i*1000)) for i in range(25)]
        rows[20] = (20*86400000, D(70000), D(64000))
        _, _, exits, _ = simulate(rows)
        self.assertEqual(len(exits), 1)
        self.assertEqual(exits[0][:2], (21*86400, "risk"))
        self.assertLess(exits[0][2], -2)

    def test_bad_input(self):
        a = sample3()
        for rows in (a[:20], a[:50]+a[51:], a[::-1]):
            with self.assertRaises(ValueError):
                simulate(rows)

    def test_reconcile(self):
        net, _, exits, _ = simulate(sample3())
        self.assertEqual(net, sum(x[2] for x in exits))
        self.assertEqual(sum(x[1] == "risk" for x in exits), 3)
