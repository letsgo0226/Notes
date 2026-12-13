import unittest
from unittest.mock import patch
from decimal import Decimal
import spot_st01 as spot


def bars():
    return [[t, None, None, None, "50000", None, t+59999] + [None]*5
            for t in (0, 60000, 120000)]


class Spot(unittest.TestCase):
    def test_closed_only(self):
        data = bars()
        data[-1][4] = "invalid"
        a, b = spot.probe(data, 125000)["records"]
        self.assertEqual([a["tick"], b["tick"]], [59, 119])
        self.assertEqual(Decimal(b["pnl"]), Decimal("-0.04"))
        self.assertTrue(b["dry_run"] and b["kill_switch"] and not b["live_armed"])

    def test_reject(self):
        for data in ([], bars()[::-1], bars()[:1]*3, bars()[:2], {"code": -1}):
            with self.assertRaises(ValueError):
                spot.probe(data, 125000)
        for now in (119999, 180000):
            with self.assertRaises(ValueError):
                spot.probe(bars(), now)
        data = bars()
        data[1][4] = "NaN"
        with self.assertRaises(ValueError):
            spot.probe(data, 125000)

    @patch("spot_st01.urllib.request.urlopen", side_effect=TimeoutError)
    def test_no_fallback(self, request):
        with self.assertRaises(TimeoutError):
            spot.fetch()
        request.assert_called_once_with(spot.URL, timeout=8)
