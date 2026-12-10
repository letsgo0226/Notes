"""Offline independent acceptance oracle; never imports net_core."""
import hashlib,json
from pathlib import Path

HERE=Path(__file__).resolve().parent
def c(x):
    return json.dumps(x,ensure_ascii=True,separators=(",",":"),sort_keys=True).encode()
def h(x):
    return hashlib.sha256(c(x)).hexdigest()
def demand(ok):
    if not ok:
        raise ValueError("network receipt refused")
def load(path):
    return json.loads(path.read_bytes())
def resolve(f,k):
    result=[[] for _ in range(f["n"])]
    for sample in range(k):
        y=sample
        for table in f["ops"]:
            y=table[y]
        result[y].append(sample)
    return result
def audit(records,trusted_tip,policy,fixture,trusted_policy):
    demand(h(policy)==trusted_policy and policy[3]==h(fixture) and policy[2]==fixture["n"])
    nodes,edges,limit,_,job=policy
    demand(type(records) is list and len(records)<=limit<=16)
    owner=nodes[0]
    k=0
    tag=h(["genesis",trusted_policy])
    for record in records:
        demand(type(record) is list and len(record)==3)
        envelope,receipt,solutions=record
        demand(type(envelope) is list and len(envelope)==6)
        src,dst,label,before,after,pin=envelope
        demand(src==owner and label==job and [src,dst] in edges and dst in nodes and dst!=src)
        demand(type(before) is type(after) is int and before==k and 1<=after-before<=2 and after<=limit)
        prev=[owner,k,tag]
        demand(pin==h(prev))
        tag=h([trusted_policy,prev,envelope])
        owner,k=dst,after
        demand(c(receipt)==c([owner,k,tag]) and c(solutions)==c(resolve(fixture,k)))
    demand(h([owner,k,tag])==trusted_tip)
    return {"receipt_sha256":h([owner,k,tag]),"generation":k,
            "status":"complete_finite_fixture" if k==limit else "partial",
            "solutions":resolve(fixture,k),"fixture_sha256":h(fixture)}
