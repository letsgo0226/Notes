"""Offline paper ledger; no network, credentials or live execution."""
import json, os, time
from decimal import Decimal
from pathlib import Path

def step(state, tick, pnl_delta="0", notional="0", symbol="BTCUSDT"):
    if symbol != "BTCUSDT" or type(tick) is not int or tick <= state["tick"]:
        raise ValueError("invalid tick")
    p, n = Decimal(pnl_delta), Decimal(notional)
    if not p.is_finite() or not n.is_finite() or not 0 <= n <= 50:
        raise ValueError("invalid simulated order")
    day = tick // 86400
    old = Decimal(state["pnl"]) if day == state["day"] else Decimal(0)
    stopped = state["stopped"] if day == state["day"] else False
    if stopped and (n or p):
        raise ValueError("daily stop latched")
    total = old + p
    return dict(tick=tick, day=day, pnl=str(total),
                stopped=stopped or total <= -2,
                live_armed=False, dry_run=True, kill_switch=True)

def initial():
    return dict(tick=-1, day=-1, pnl="0", stopped=False,
                live_armed=False, dry_run=True, kill_switch=True)

def save(path, state):
    path = Path(path)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as f:
        json.dump(state, f, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def load(path):
    s = json.loads(Path(path).read_text())
    if s.get("live_armed") is not False or s.get("dry_run") is not True or s.get("kill_switch") is not True:
        raise ValueError("unsafe checkpoint")
    if type(s["tick"]) is not int or s["tick"] < 0 or s["day"] != s["tick"] // 86400 or type(s["stopped"]) is not bool:
        raise ValueError("invalid checkpoint")
    p = Decimal(s["pnl"])
    if not p.is_finite() or (p <= -2 and not s["stopped"]):
        raise ValueError("invalid ledger")
    return s

def run(path, seconds=5):
    if not 1 <= seconds <= 60:
        raise ValueError("bounded research run only")
    s = load(path) if Path(path).exists() else initial()
    for _ in range(seconds):
        tick = int(time.time())
        if tick > s["tick"]:
            s = step(s, tick)
            save(path, s)
        time.sleep(1)
    return s

if __name__ == "__main__":
    import sys
    print(json.dumps(run(sys.argv[1])))
