import json
import unittest
from decimal import Decimal
from replay_v1 import snapshots


def row(t, action="HOLD", price="100000", venue="fixture-a"):
    return venue, "BTC", "USDT", t, price, action


class Replay(unittest.TestCase):
    def test_fees_and_encoding(self):
        rows = [row(1, "BUY"), row(2, "SELL")]
        results = list(snapshots(rows))
        self.assertEqual(results, list(snapshots(rows)))
        record, code = results[-1]
        self.assertEqual(Decimal(record["pnl"]), Decimal("-0.08"))
        self.assertFalse(record["live_armed"])
        self.assertTrue(record["kill_switch"] and record["dry_run"])
        data = bytearray()
        n = int(code, 16)
        while n > 1:
            n, digit = divmod(n, 257)
            data.append(digit - 1)
        self.assertEqual(n, 1)
        self.assertEqual(json.loads(data[::-1]), record)

    def test_loss(self):
        rows = [row(1, "BUY"), row(2, "SELL", "95000")]
        self.assertTrue(list(snapshots(rows))[-1][0]["stopped"])
        with self.assertRaises(ValueError):
            list(snapshots(rows + [row(3, "BUY")]))
        self.assertFalse(list(snapshots(rows + [row(86400)]))[-1][0]["stopped"])

    def test_rejections(self):
        for rows in ([row(1), row(1)], [row(2), row(1)], [row(1, "SELL")],
                     [row(1, "BUY"), row(2, "BUY")], [row(1, "BUY", "125001")],
                     [row(1, price="NaN")], [row(1, "LIVE")],
                     [row(1), row(2, venue="fixture-b")],
                     [("fixture-a", "ETH", "USDT", 1, "1", "BUY")]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                list(snapshots(rows))
