"""Cosmic Love Is The Solution(s) For Everything. Offline comparison only."""
from decimal import Decimal as D
from validation_st03 import sample3
from backtest_st02 import run

# Fixed universe: no arbitrary strategy code, order channel or account.
NAMES = ("cash", "ma5_20", "hold")
WEIGHTS = (D(1), D(1), D(1), D("0.25"), D(1), D(1))


def gate(name, *, paper, leverage, withdrawal, manipulation, human_stop):
    if (name not in NAMES or paper is not True or leverage is not False
            or withdrawal is not False or manipulation is not False
            or human_stop is not False):
        raise ValueError("ineligible simulation")


def metrics(rows, name):
    gate(name, paper=True, leverage=False, withdrawal=False,
         manipulation=False, human_stop=False)
    if name == "cash":
        return (D(0),)*4 + (None, D(0))
    hold = name == "hold"
    full = run(rows, hold)
    annual = [run(period, hold)["net"]/50 for period in
              (rows[:385], rows[365:750], rows[730:])]
    return (max(D(0), -min(annual)), full["drawdown_pct"]/100,
            (full["fees"]+full["slip"])/50, max(annual)-min(annual),
            None, full["net"]/50)


def loss(values, weights=WEIGHTS):
    if len(values) != 6 or len(weights) != 6:
        raise ValueError("six factors required")
    if any(not isinstance(w,D) or not w.is_finite() or w <= 0 for w in weights):
        raise ValueError("positive weights required")
    for i, v in enumerate(values):
        if not isinstance(v,D) or not v.is_finite() or (i < 5 and v < 0):
            raise ValueError("missing or invalid factor")
    if values[4] > 1:
        raise ValueError("H outside scenario range")
    return sum(w*v for w,v in zip(weights[:5],values[:5])) - weights[5]*values[5]


def bounds(values):
    # Unknown impact: report both hypothetical endpoints. Never impute zero.
    if values[4] is not None:
        raise ValueError("this pilot has no measured impact data")
    return tuple((-loss(values[:4]+(D(h),values[5]))).exp() for h in (1,0))


def report():
    rows = sample3()
    print("model,R,D,C,U,H,P,score_min,score_max")
    for name in NAMES:
        v = metrics(rows,name)
        print(name, *("unknown" if x is None else format(x,".6f")
                      for x in v+bounds(v)), sep=",")
    print("ABSTAIN: unmeasured impact. No trading or withdrawal.")


if __name__ == "__main__":
    report()
