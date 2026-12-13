"""Paper-only BTCUSDT one-minute pilot. One observation per invocation."""
import json
import sqlite3
import time
import urllib.request
from decimal import Decimal as D
from pathlib import Path
from replay_v1 import LOT, FEE
from spot_st01 import URL

MODES = ("hold", "ma", "trail")


def replay(series):
    results = {}
    for mode in MODES:
        cash = D(50)
        peak = D(0)
        position = target = locked = False
        fills = 0
        for i, p in enumerate(series):
            if i < 19:
                continue
            # Target fixed on previous closed minute. Fill at next close.
            if target != position:
                amount = LOT*p*(D("1.0005") if target else D("0.9995"))
                if target and (amount > 50 or amount*(1+FEE) > cash):
                    raise ValueError("paper entry exceeds budget")
                cash += -amount*(1+FEE) if target else amount*(1-FEE)
                position = target
                peak = p if position else D(0)
                fills += 1
            peak = max(peak, p) if position else D(0)
            signal = sum(series[i-4:i+1])*4 > sum(series[i-19:i+1])
            if not signal:
                locked = False
            if mode == "trail" and position and (peak-p)*LOT >= 2:
                locked = True
            target = mode == "hold" or (signal and not locked)
        results[mode] = dict(fills=fills, long=position, next_long=target,
                             marked_pnl=str(cash+(series[-1]*LOT if position else 0)-50))
    return results


def observe(path, bars, now, init=False):
    minute = now//60000*60000
    if type(bars) is not list or len(bars) != 21:
        raise ValueError("expected 21 bars")
    prices = []
    for i, row in enumerate(bars):
        t = minute+(i-20)*60000
        if len(row) != 12 or row[0] != t or row[6] != t+59999:
            raise ValueError("stale or missing bar")
        if i < 20:
            p = D(row[4])
            if not p.is_finite() or p <= 0:
                raise ValueError("bad close")
            prices.append((t, str(p)))
    uri = Path(path).resolve().as_uri() + ("?mode=rwc" if init else "?mode=rw")
    db = sqlite3.connect(uri, uri=True)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            if init:
                db.execute("CREATE TABLE pilot_v1(t INTEGER PRIMARY KEY, price TEXT NOT NULL)")
                db.executemany("INSERT INTO pilot_v1 VALUES (?,?)", prices)
            saved = db.execute("SELECT t,price FROM pilot_v1 ORDER BY t").fetchall()
            if len(saved)<20 or any(b[0]-a[0]!=60000 for a,b in zip(saved,saved[1:])):
                raise ValueError("broken history")
            delta = prices[-1][0]-saved[-1][0]
            if delta not in (0,60000) or saved[-19:] != (prices[:-1] if delta else prices[1:]):
                raise ValueError("gap or revised close")
            if delta:
                db.execute("INSERT INTO pilot_v1 VALUES (?,?)", prices[-1])
                saved.append(prices[-1])
            series = [D(p) for _,p in saved]
            if any(not p.is_finite() or p <= 0 for p in series):
                raise ValueError("bad history")
            return dict(paper=True, withdrawable=0, last_open_ms=saved[-1][0],
                        forward_minutes=len(saved)-20, models=replay(series))
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("db")
    parser.add_argument("--init", action="store_true")
    args = parser.parse_args()
    url = URL.replace("limit=3", "limit=21")
    with urllib.request.urlopen(url, timeout=10) as response:
        if response.geturl()!=url or response.status!=200:
            raise ValueError("unexpected response")
        data = response.read(65537)
    if len(data)>65536:
        raise ValueError("large response")
    print(json.dumps(observe(args.db, json.loads(data), time.time_ns()//1000000, args.init)))
