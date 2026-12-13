"""Binance spot BTCUSDT 1d, UTC Aug-Nov 2026. Offline, no optimization.
20 warmup days. Signal on previous close, fill next open, liquidate last close.
Drawdown sampled on closing equity; excludes intraday excursions.
"""
import csv
from decimal import Decimal as D
from pathlib import Path
import engine
from replay_v1 import LOT, FEE


def sample():
    with Path(__file__).with_name("btc_st02.csv").open() as stream:
        rows = [(int(t), D(o), D(c)) for t, o, c in list(csv.reader(stream))[1:]]
    if len(rows) != 122 or rows[0][0] != 1785542400000:
        raise ValueError("incomplete sample")
    return rows


def run(rows, hold=False, bps=5):
    if len(rows) <= 20 or type(bps) is not int or not 0 <= bps <= 100:
        raise ValueError("invalid window or slippage")
    cash = peak = D(50)
    fees = slip = dd = basis = D(0)
    trades = stops = 0
    closes = []
    state = engine.initial()
    events = []

    def fill(tick, price, buy):
        nonlocal cash, fees, slip, basis, trades, state, stops
        raw = price * LOT
        impact = raw * bps / 10000
        amount = raw + impact if buy else raw - impact
        fee = amount * FEE
        flow = (-amount if buy else amount) - fee
        if cash + flow < 0:
            raise ValueError("insufficient cash")
        state = engine.step(state, tick, str(0 if buy else flow - basis), str(amount))
        stops += int(state["stopped"])
        cash += flow
        fees += fee
        slip += impact
        basis = -flow if buy else D(0)
        trades += int(not buy)
        events.append((tick, "BUY" if buy else "SELL", str(price)))

    for i, (t, opening, close) in enumerate(rows):
        if (type(t) is not int or t != rows[0][0] + i*86400000 or t % 86400000
                or any(not p.is_finite() or p <= 0 for p in (opening, close))):
            raise ValueError("bad daily series")
        if i >= 20:
            want = hold or sum(closes[-5:])*4 > sum(closes[-20:])
            if want != bool(basis):
                fill(t//1000, opening, want)
            if i == len(rows)-1 and basis:
                fill(t//1000 + 86399, close, False)
            equity = cash + (LOT*close if basis else 0)
            peak = max(peak, equity)
            dd = max(dd, (peak-equity)/peak)
        closes.append(close)
    return dict(net=cash-50, gross=cash-50+fees+slip, fees=fees, slip=slip,
                drawdown_pct=dd*100, trades=trades, stops=stops, events=events)


if __name__ == "__main__":
    for hold in (False, True):
        for bps in (0, 5, 20):
            result = run(sample(), hold, bps)
            result.pop("events")
            print("hold" if hold else "MA5/20", bps, result)
