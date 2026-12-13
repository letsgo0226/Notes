"""Bounded offline counterexample search. No order or payment adapters."""
import hashlib
import itertools
import json
from audit_st05 import vm, SHA
from cl_st06 import NAMES, bounds, metrics, sample3

# ST05 tape symbols: observe, challenge, repair, verify, block.
RULES = [[0,1,1,0,1],[1,2,2,0,1],[2,3,3,0,1],[3,4,4,0,1],[4,5,5,0,1]]


def check_trace(events):
    tape = {str(i): x for i,x in enumerate(events)}
    if any(type(x) is not int or x <= 0 for x in events):
        raise ValueError("invalid tape")
    start = vm("encode", data=json.dumps([RULES,0,0,tape]).encode()).strip()
    end = vm("run", start, "5").strip()
    if json.loads(vm("decode", end)) != [RULES,5,5,{}]:
        raise ValueError("invalid trace")


def reflect(intervals):
    if set(intervals) != set(NAMES):
        raise ValueError("unexpected model")
    for lo,hi in intervals.values():
        if not (lo.is_finite() and hi.is_finite() and 0 < lo <= hi):
            raise ValueError("invalid interval")
    # Challenge a hypothetical shortcut, never the ST06 abstention itself.
    optimistic = max(NAMES, key=lambda k: intervals[k][1])
    failures = []
    for corner in itertools.product((0,1),repeat=len(NAMES)):
        scores = {k:intervals[k][v] for k,v in zip(NAMES,corner)}
        if scores[optimistic] < max(scores.values()):
            failures.append(corner)
    robust = [k for k in NAMES if all(intervals[k][0] > intervals[j][1]
                                    for j in NAMES if j != k)]
    return optimistic, failures, robust


def certificate():
    rows = sample3()
    limits = {k:bounds(metrics(rows,k)) for k in NAMES}
    candidate, failures, robust = reflect(limits)
    # Independent pairwise witness for non-dominance.
    if not failures or robust or not any(limits[k][1] > limits[candidate][0]
                                         for k in NAMES if k != candidate):
        raise ValueError("changed baseline: review required")
    check_trace([1,2,3,4,5])
    record = dict(core=SHA, models=NAMES, intervals=limits, shortcut=candidate,
                  counterexamples=failures, corners=8, decision="ABSTAIN",
                  route="UNKNOWN", settlement="BLOCK_SETTLEMENT", withdrawable=0,
                  paper=True, live=False)
    payload = json.dumps(record,default=str,sort_keys=True,separators=(",",":"))
    return payload, hashlib.sha256(payload.encode()).hexdigest()


if __name__ == "__main__":
    print(*certificate(),sep="\n")
