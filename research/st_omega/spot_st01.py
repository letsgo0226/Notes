"""One-shot BTCUSDT public spot probe. Fixed paper round trip, no signals."""
import json
import time
import urllib.request
from replay_v1 import snapshots

URL = "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=3"


def probe(bars, now_ms):
    if type(bars) is not list or len(bars) != 3 or type(now_ms) is not int:
        raise ValueError("expected three minute bars and UTC milliseconds")
    minute = now_ms // 60000 * 60000
    for i, bar in enumerate(bars):
        start = minute + (i - 2) * 60000
        if (type(bar) is not list or len(bar) != 12 or type(bar[0]) is not int
                or type(bar[6]) is not int or bar[0] != start or bar[6] != start + 59999):
            raise ValueError("stale, misaligned or missing bar")
    # Map closed bars into the synthetic fill venue. Never trade the forming bar.
    rows = [("fixture-a", "BTC", "USDT", bar[6] // 1000, bar[4], action)
            for bar, action in zip(bars[:2], ("BUY", "SELL"))]
    records = [record for record, _ in snapshots(rows)]
    return dict(source="Binance spot BTCUSDT 1m", observed_ms=now_ms,
                model="synthetic close fills, 10 bps per side", records=records)


def fetch():
    with urllib.request.urlopen(URL, timeout=8) as response:
        if response.status != 200 or response.geturl() != URL:
            raise ValueError("unexpected response")
        data = response.read(16385)
    if len(data) > 16384:
        raise ValueError("oversized response")
    return probe(json.loads(data), time.time_ns() // 1000000)


if __name__ == "__main__":
    print(json.dumps(fetch(), sort_keys=True))
