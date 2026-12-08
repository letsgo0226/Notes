"""Approved finite machine tables only. Does not load machine code or use a network."""
import argparse,json,os,re,stat,sys
from pathlib import Path
from core import R,V
from verify import audit,canon,sha
ROOT=Path(__file__).resolve().parent
def req(ok):
    if not ok:raise ValueError("admission rejected")
def unique(pairs):
    out=dict(pairs)
    req(len(out)==len(pairs))
    return out
def read(path):
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as f:
        st=os.fstat(f.fileno());req(stat.S_ISREG(st.st_mode) and st.st_size<=65536)
        raw=f.read(65537);req(len(raw)<=65536)
    return json.loads(raw,object_pairs_hook=unique)
def approved(root=ROOT):
    reg=read(root/"admission.json")
    req(type(reg)==dict and set(reg)=={"schema","units"} and type(reg["schema"])==int and reg["schema"]==1)
    rows=reg["units"];req(type(rows)==list and 1<=len(rows)<=16)
    out={}
    for t in rows:
        req(type(t)==dict and set(t)=={"id","sha256","max_steps","depends"})
        k=t["id"];p=t["sha256"];b=t["max_steps"];d=t["depends"]
        req(type(k)==str and re.fullmatch(r"[a-z][a-z0-9-]{0,23}",k) and k not in out)
        req(type(p)==str and re.fullmatch(r"[0-9a-f]{64}",p) and type(b)==int and 1<=b<=512)
        req(type(d)==list and len(d)<=16 and all(type(x)==str and x in out for x in d) and len(set(d))==len(d))
        out[k]=t
    return out
def run_unit(uid,budget,prior=None,pin=None,root=ROOT):
    index=approved(root);req(type(uid)==str and uid in index);entry=index[uid]
    m=read(root/"units"/(uid+".json"));V(m);req(sha(m)==entry["sha256"])
    n=0
    if prior is not None:
        req(type(pin)==str and re.fullmatch(r"[0-9a-f]{64}",pin))
        observed=audit(m,prior);req(prior["unit"]==uid and pin==observed);n=prior["config"][2]
    else: req(pin is None)
    req(type(budget)==int and 0<=budget<=entry["max_steps"]-n)
    config=R(m,budget,None if prior is None else prior["config"][:4])
    out={"schema":1,"unit":uid,"machine_sha256":sha(m),"config":config}
    audit(m,out)
    return out
def batch(root=ROOT):
    out={}; proof={}
    for k,meta in approved(root).items():
        if any(out[x]!="halt" for x in meta["depends"]):
            out[k]="blocked";continue
        try:c=run_unit(k,meta["max_steps"],root=root)
        except (OSError,ValueError,TypeError,RecursionError):
            out[k]="rejected";continue
        out[k]=c["config"][-1];proof[k]=sha(c)
    return {"status":out,"proof_sha256":proof}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("unit",nargs="?");parser.add_argument("steps",nargs="?",type=int)
    parser.add_argument("--resume");parser.add_argument("--trusted-pin");parser.add_argument("--batch",action="store_true")
    a=parser.parse_args()
    if a.batch:
        req(a.unit is None and a.steps is None and a.resume is None and a.trusted_pin is None)
        print(canon(batch()).decode());return
    req(a.unit is not None and a.steps is not None and ((a.resume is None)==(a.trusted_pin is None)))
    print(canon(run_unit(a.unit,a.steps,read(a.resume) if a.resume else None,a.trusted_pin)).decode())
if __name__=="__main__":
    main()
