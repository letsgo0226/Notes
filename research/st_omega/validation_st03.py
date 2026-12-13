"""Offline BTCUSDT retrospective validation. No order transport."""
import csv
from datetime import datetime, timezone
from decimal import Decimal as D
from pathlib import Path
from replay_v1 import FEE, LOT
from backtest_st02 import run
import engine


def sample3():
    with Path(__file__).with_name("btc_st03.csv").open() as stream:
        rows = [(int(t), D(o), D(c)) for t, o, c in list(csv.reader(stream))[1:]]
    if len(rows) != 1116 or rows[0][0] != 1639267200000:
        raise ValueError("wrong sample")
    return rows


def simulate(rows, guard=True):
    # Identical exposure and cost assumptions to ST02.
    cash = peak = D(50)
    basis = dd = worst = D(0)
    state = engine.initial()
    closes, exits = [], []
    locked = pending = False
    if len(rows) <= 20:
        raise ValueError("missing warmup")
    for i, (t, op, close) in enumerate(rows):
        if (type(t) is not int or t % 86400000 or t != rows[0][0]+86400000*i
                or any(not p.is_finite() or p <= 0 for p in (op, close))):
            raise ValueError("invalid daily bar")
        if i >= 20:
            signal = sum(closes[-5:])*4 > sum(closes[-20:])
            if not signal:
                locked = False
            if pending and signal:
                locked = True
            buy = signal and not locked and not basis
            sell = basis and (pending or not signal)
            for price, tick, reason in ((op, t//1000, "risk" if pending else "signal"),
                                        (close, t//1000+86399, "end")):
                if reason == "end":
                    if i != len(rows)-1 or not basis:
                        continue
                    buy, sell = False, True
                if not (buy or sell):
                    continue
                amount = price*LOT*(D("1.0005") if buy else D("0.9995"))
                flow = -amount*(1+FEE) if buy else amount*(1-FEE)
                pnl = D(0) if buy else flow-basis
                state = engine.step(state, tick, str(pnl), str(amount))
                cash += flow
                if cash < 0:
                    raise ValueError("negative cash")
                if sell:
                    exits.append((tick, reason, pnl))
                basis = -flow if buy else D(0)
            mark = close*LOT if basis else D(0)
            worst = min(worst, mark-basis)
            pending = guard and bool(basis) and mark-basis <= -2
            peak = max(peak, cash+mark)
            dd = max(dd, (peak-cash-mark)/peak)
        closes.append(close)
    return cash-50, dd*100, exits, worst


def report():
    rows = sample3()
    groups = {}
    for i, (t, _, _) in enumerate(rows[20:], 20):
        dt = datetime.fromtimestamp(t//1000, timezone.utc)
        for key in (str(dt.year), f"{dt.year}Q{(dt.month-1)//3+1}"):
            groups.setdefault(key, []).append(i)
    groups["all"] = [20, len(rows)-1]
    print("window,return_pct,regime,hold,ma,guard,guard_dd_pct,trades,risk_exits,worst_mark")
    for key, idx in groups.items():
        window = rows[idx[0]-20:idx[-1]+1]
        change = (window[-1][2]/window[20][1]-1)*100
        label = "up" if change > 10 else "down" if change < -10 else "flat"
        net, dd, exits, worst = simulate(window)
        print(f"{key},{change:.2f},{label},{run(window,True)['net']:.6f},"
              f"{run(window)['net']:.6f},{net:.6f},{dd:.3f},{len(exits)},"
              f"{sum(e[1]=='risk' for e in exits)},{worst:.6f}")


if __name__ == "__main__":
    report()
