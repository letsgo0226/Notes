"""Exhaustive semantic equivalence to the declared finite spec, not to unknown source code."""
import argparse,itertools,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from runner import read,req
from core import V
from verify import canon,sha
def domain(n):
    for k in range(n+2):
        for p in itertools.product("01",repeat=k):yield "".join(p)
def check(spec,obj):
    req(type(spec) is dict and set(spec)=={"schema","width","predicate","parameter","example"})
    n,x,op,a=map(spec.get,("width","example","predicate","parameter"))
    req(type(spec["schema"]) is int and spec["schema"]==1 and type(n) is int and 1<=n<=4)
    req(type(x) is str and len(x)==n and not(set(x)-{"0","1"}) and type(a) is int and type(op) is str)
    req((op=="count_ge" and a in range(n+1)) or (op=="parity" and a in range(2)) or (op=="bit" and a in range(n)))
    req(type(obj) is dict and set(obj)=={"schema","spec_sha256","machine_sha256","machine","step_bound","admission"})
    req(type(obj["schema"]) is int and obj["schema"]==1 and obj["admission"]=="pending_review"
        and obj["spec_sha256"]==sha(spec) and type(obj["step_bound"]) is int and obj["step_bound"]==n+1)
    m=obj["machine"];V(m)
    req(m[1]==x and sha(m)==obj["machine_sha256"] and len(canon(m))+1<=2048)
    count=0
    for string in itertools.chain(domain(n),("X", "X"+x)):
        q=m[0];head=0;tape=list(string.ljust(n+2,"_"))
        for _ in range(n+1):
            req(0<=head<len(tape))
            hit=[row for row in m[2] if row[:2]==[q,tape[head]]]
            if not hit:break
            req(len(hit)==1)
            _,_,q,tape[head],move=hit[0];head+=move
        req(0<=head<len(tape) and not any(row[:2]==[q,tape[head]] for row in m[2]))
        if len(string)==n and set(string)<=set("01"):
            bits=list(map(int,string))
            expected=(sum(bits)>a-1) if op=="count_ge" else ((sum(bits)-a)%2==0) if op=="parity" else bool(bits[a])
            want=list(string)+[str(int(expected))]
            req(q=="accept" and head==n and tape[:n+1]==want and tape[n+1:] == ["_"])
        else:
            req(q!="accept")
        count+=1
    return {"cases":count,"status":"verified_finite_spec","spec_sha256":sha(spec),
            "prototype_sha256":sha(m),"admission":"pending_review"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("spec");p.add_argument("package");a=p.parse_args()
    print(canon(check(read(a.spec),read(a.package))).decode())
