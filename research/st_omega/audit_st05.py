"""Read-only bounded audit of a ST04 SQLite snapshot. No payment interface."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
from decimal import Decimal as D
from forward_st04 import replay, MODES

CORE = Path(__file__).with_name("core_st05.sh")
SHA = "94d7f45b1e552d7b26ca7fae4885a91004335642b001a2a6d1c09d631f07e9d8"


def vm(*args, data=b""):
    if hashlib.sha256(CORE.read_bytes()).hexdigest() != SHA:
        raise ValueError("kernel mismatch")
    return subprocess.run(["/bin/sh", str(CORE), *args], input=data,
                          capture_output=True, check=True, timeout=5).stdout


def verify(actions, long):
    # 1 = buy, 2 = sell. Illegal transitions halt before consuming the tape.
    tape = {str(i): a for i, a in enumerate(actions)}
    rules = [[0,1,1,0,1],[1,2,0,0,1]]
    code = vm("encode", data=json.dumps([rules,0,0,tape]).encode()).strip()
    end = vm("run", code, str(len(actions))).strip()
    if json.loads(vm("decode", end)) != [rules,int(long),len(actions),{}]:
        raise ValueError("position mismatch")


def audit(path):
    db = sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro", uri=True)
    try:
        rows = db.execute("SELECT t,price FROM pilot_v1 ORDER BY t LIMIT 261").fetchall()
    finally:
        db.close()
    if not 20 <= len(rows) <= 260:
        raise ValueError("requires 20 warmup and at most 240 forward minutes")
    prices = []
    for i,(t, price) in enumerate(rows):
        p = D(price)
        if (type(t) is not int or t < 0 or t % 60000 or t != rows[0][0]+i*60000
                or not p.is_finite() or not 0 < p < 10**9 or p.as_tuple().exponent < -8):
            raise ValueError("invalid history")
        prices.append(p)
    history = [replay(prices[:i]) for i in range(20,len(prices)+1)]
    out = {}
    for mode in MODES:
        actions = []
        basis = realized = fees = D(0)
        for i, frame in enumerate(history):
            rec = frame[mode]
            if rec["long"] != (i > 0 and history[i-1][mode]["next_long"]):
                raise ValueError("execution delay mismatch")
            mark = prices[19+i]*D("0.0004")
            if bool(basis) != rec["long"]:
                buy = rec["long"]
                actions.append(1 if buy else 2)
                gross = mark + (mark if buy else -mark)/2000
                fee = gross/1000
                fees += fee
                if buy:
                    basis = gross+fee
                else:
                    realized += gross-fee-basis
                    basis = D(0)
            floating = mark-basis if basis else D(0)
            if len(actions) != rec["fills"] or realized+floating != D(rec["marked_pnl"]):
                raise ValueError("ledger mismatch")
        verify(actions, rec["long"])
        out[mode] = dict(realized=str(realized), unrealized=str(floating),
                         fees=str(fees), fills=len(actions))
    return dict(paper=True, withdrawable=0, last_open_ms=rows[-1][0], models=out)


if __name__ == "__main__":
    import sys
    print(json.dumps(audit(sys.argv[1]), sort_keys=True))
