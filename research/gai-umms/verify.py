# Independent finite replay. Does not import the runner or execute registry data.
import hashlib,json,re,sys
from pathlib import Path
def blob(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
def sha(x):return hashlib.sha256(blob(x)).hexdigest()
def get(p):
    with open(p,"rb") as f:b=f.read(65537)
    if len(b)>65536:raise ValueError("oversized")
    def unique(seq):
        if len(dict(seq))!=len(seq):raise ValueError("duplicate key")
        return dict(seq)
    return json.loads(b,object_pairs_hook=unique)
def require(ok):
    if not ok:raise ValueError("verification failed")
SPEC={
"history":{"states":[6,5,3,2,0],"terminal":0},
"information":{"bytes":256,"sha256":"40aff2e9d2d8922e47afd4648e6967497158785fbd1da870e7110266bf944880"},
"counterfactual":{"same_input":2,"model_x":1,"model_y":0},
"backward":{"candidates":27,"cost":6,"path":[1,1,2]},
"fixed":{"point":[3],"two_cycle_only":True},
"retry_demo":{"example":"bounded_retry"},"failure_demo":{"example":"bounded_failure"}}
def verify(r,c,pin=None):
    require(type(r) is dict and r.keys()=={"schema","mode","dimensions","tasks"} and type(r["schema"]) is int and r["schema"]==1 and r["mode"]=="synthetic_offline")
    dims=r["dimensions"]; tasks=r["tasks"]
    require(type(dims) is list and 1<=len(dims)<=16 and all(type(d) is str and re.fullmatch(r"[a-z][a-z0-9_]{0,31}",d) for d in dims) and len(set(dims))==len(dims))
    require(type(tasks) is list and 1<=len(tasks)<=16)
    states={}; attempts={}
    for t in tasks:
        require(type(t) is dict and t.keys()=={"id","op","dims","deps","attempts"})
        k=t["id"]; dep=t["deps"]; dim=t["dims"]
        require(type(k) is str and len(k)<=24 and k.isascii() and k.replace("-","").isalnum() and k not in states)
        require(type(t["op"]) is str and t["op"] in SPEC and type(t["attempts"]) is int and 1<=t["attempts"]<=3)
        require(type(dep) is list and len(dep)<=16 and all(type(v) is str and v in states for v in dep) and len(set(dep))==len(dep))
        require(type(dim) is list and 1<=len(dim)<=len(dims) and all(type(v) is str and v in dims for v in dim) and len(set(dim))==len(dim))
        states[k]="pending";attempts[k]=0
    root=sha(r)
    require(type(c) is dict and c.keys()=={"schema","registry_sha256","events"} and type(c["schema"]) is int and c["schema"]==1 and c["registry_sha256"]==root)
    require(type(c["events"]) is list and 0<=len(c["events"])<=48)
    tip=root
    for n,event in enumerate(c["events"],1):
        eligible=[t for t in tasks if states[t["id"]] in ("retry","pending") and all(states[d]=="ok" for d in t["deps"])]
        require(bool(eligible))
        t=eligible[0];k=t["id"];op=t["op"];attempts[k]+=1;a=attempts[k]
        ok=op!="failure_demo" and (op!="retry_demo" or a==2)
        status="ok" if ok else "failed" if a==t["attempts"] else "retry"
        e={"step":n,"task":k,"try":a,"outcome":status,"data":SPEC[op],"previous":tip}
        tip=sha(e);e["sha256"]=tip
        require(blob(event)==blob(e))
        states[k]=status
    if pin is not None:require(pin==tip)
    ready=any(states[t["id"]] in ("retry","pending") and all(states[d]=="ok" for d in t["deps"]) for t in tasks)
    for k in states:
        if states[k]!="pending":continue
        task=next(t for t in tasks if t["id"]==k)
        if any(states[d] in ("failed","blocked") for d in task["deps"]):states[k]="blocked"
    return {"tip":tip,"registry":root,"steps":len(c["events"]),"status":"BUDGET_PREFIX" if ready else "TERMINAL","tasks":states}
if __name__=="__main__":
    if len(sys.argv) not in (3,4):sys.exit("verify.py registry.json checkpoint.json [trusted_tip]")
    print(json.dumps(verify(get(sys.argv[1]),get(sys.argv[2]),sys.argv[3] if len(sys.argv)==4 else None),sort_keys=True))
