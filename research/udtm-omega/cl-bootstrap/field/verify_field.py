"""Independent inverse-set verification. No import of the Quine core."""
import hashlib,json
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def sha(v):return hashlib.sha256(canonical(v)).hexdigest()
def check(ok):
    if not ok:raise ValueError("invalid finite-field proof")
def parameters(p):
    check(type(p) is dict and set(p)=={"n","ops"})
    n,t=p["n"],p["ops"]
    check(type(n) is int and 1<=n<=16 and type(t) is list and len(t)<=8)
    for row in t:
        check(type(row) is list and len(row)==n and all(type(x) is int and 0<=x<n for x in row))
    return n,t
def verify(p,c):
    n,t=parameters(p)
    check(type(c) is list and len(c)==5 and type(c[0]) is int and c[0]==1
         and c[1]==sha(p) and c[4]=="self_pending")
    k=c[2]
    check(type(k) is int and k in range(n+1))
    y=[]
    for v in range(n):
        q={v}
        for f in reversed(t):q={s for s,u in enumerate(f) if u in q}
        candidates=sorted(q.intersection(range(k)))
        y.append(["partial" if k<n else "solutions" if candidates else "no_solution_finite_domain",candidates])
    check(canonical(c[3])==canonical(y))
    return {"problem_sha256":sha(p),"generation":k,"receipt_sha256":sha(c)}
