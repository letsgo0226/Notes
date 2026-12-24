"""Finite boolean predicate -> reviewed deterministic single-tape transition data."""
import argparse,sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from runner import read,req
from core import V
from verify import canon,sha
def header(spec):
    req(type(spec) is dict and set(spec)=={"schema","width","predicate","parameter","example"})
    n=spec["width"];op=spec["predicate"];a=spec["parameter"];x=spec["example"]
    req(type(spec["schema"]) is int and spec["schema"]==1 and type(n) is int and 1<=n<=4)
    req(type(op) is str and op in ("count_ge","parity","bit") and type(a) is int)
    req((op=="count_ge" and 0<=a<=n) or (op=="parity" and a in (0,1)) or (op=="bit" and 0<=a<n))
    req(type(x) is str and len(x)==n and set(x)<={"0","1"})
    return n,op,a,x
def transform(spec):
    n,op,a,x=header(spec);rules=[]
    for k in range(n+1):
        for p in itertools.product("01",repeat=k):
            b="".join(p);q="q"+b
            if k<n:
                for c in "01":rules.append([q,c,q+c,c,1])
            else:
                ones=b.count("1")
                yes={"count_ge":ones>=a, "parity":ones%2==a, "bit":int(b[min(a,n-1)])==1}[op]
                rules.append([q,"_","accept",str(int(yes)),0])
    m=["q",x,rules];V(m);req(len(canon(m))+1<=2048)
    return {"schema":1,"spec_sha256":sha(spec),"machine_sha256":sha(m),
            "machine":m,"step_bound":n+1,"admission":"pending_review"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("spec");a=p.parse_args()
    print(canon(transform(read(a.spec))).decode())
