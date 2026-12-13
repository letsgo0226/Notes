"""Finite offline dovetailing. Each turn inspects one edge of one prefix."""
from collections import deque
from dataclasses import asdict
import hashlib
import json
from audit_st05 import vm
from ufa_v2 import LEGS, Leg, W, SOURCE, TARGET

GRAPH = LEGS + (
    Leg(W,"Kraken:fiat","Deposit and conversion not established"),
    Leg("Kraken:fiat",TARGET,"Kraken 360000382423 third-party withdrawal","NO"),
    Leg(W,"Crypto.com:retail:USD","Deposit and conversion not established"),
    Leg("Crypto.com:retail:USD",TARGET,"Crypto.com 8488965 retail SWIFT","NO"),
)
LABELS = ("MODEL_ONLY","UNKNOWN","UNLISTED","UNSUPPORTED")
VERSION = hashlib.sha256(json.dumps([asdict(e) for e in GRAPH],sort_keys=True).encode()).hexdigest()


def advance(budget, checkpoint=None):
    if type(budget) is not int or not 1 <= budget <= 10000:
        raise ValueError("invalid budget")
    queue = deque([([SOURCE], [], 0)])
    done = []
    steps = 0

    def snapshot():
        return dict(graph=VERSION, steps=steps, queue=list(queue), routes=list(done),
                    decision="BLOCK_SETTLEMENT", withdrawable=0)

    def tick():
        nonlocal steps
        nodes, ranks, cursor = queue.popleft()
        steps += 1
        edge = GRAPH[cursor]
        if cursor+1 < len(GRAPH):
            queue.append((nodes,ranks,cursor+1))
        if edge.src != nodes[-1] or edge.dst in nodes:
            return
        path = nodes+[edge.dst]
        scores = ranks+[LABELS.index(edge.verdict())]
        if edge.dst == TARGET:
            done.append(dict(path=path, ranks=scores, status=LABELS[max(scores)]))
        else:
            queue.append((path,scores,0))

    if checkpoint is not None:
        n = checkpoint["steps"]
        if type(n) is not int or not 0 <= n <= 10000:
            raise ValueError("bad checkpoint")
        # Bounded reconstruction rejects even a rehashed altered frontier.
        for _ in range(n):
            if not queue:
                raise ValueError("past end")
            tick()
        if json.dumps(checkpoint,sort_keys=True) != json.dumps(snapshot(),sort_keys=True):
            raise ValueError("changed snapshot")
    for _ in range(budget):
        if not queue:
            break
        tick()
    return snapshot()


def verify_vm(route):
    # Tape symbols 1..4 carry severity. State accumulates worst evidence.
    scores = route["ranks"]
    rules = [[q,a+1,max(q,a),0,1] for q in range(4) for a in range(4)]
    tape = {str(i):a+1 for i,a in enumerate(scores)}
    code = vm("encode",data=json.dumps([rules,0,0,tape]).encode()).strip()
    end = vm("run",code,str(len(scores))).strip()
    if json.loads(vm("decode",end)) != [rules,LABELS.index(route["status"]),len(scores),{}]:
        raise ValueError("VM disagreement")


if __name__ == "__main__":
    state = advance(17)
    while state["queue"]:
        state = advance(17,json.loads(json.dumps(state)))
    for route in state["routes"]:
        verify_vm(route)
    print(json.dumps(state,sort_keys=True))
