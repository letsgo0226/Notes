# Python 3 standard library. Offline reviewed functions only; registry data is never executed.
import hashlib, itertools, json, os, re, sys, tempfile
from pathlib import Path

MAX_BYTES=65536
MAX_TASKS=16
MAX_ATTEMPTS=3
MAX_TOTAL=48
DIMS=("time","space","information","epistemic","causal","ethical","possible_worlds","computation","operator","higher_order_operator")
OPS={"history","information","counterfactual","backward","fixed","retry_demo","failure_demo"}
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False,ensure_ascii=True).encode()
def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()
def pairs(xs):
    d={}
    for k,v in xs:
        if k in d: raise ValueError("duplicate key")
        d[k]=v
    return d
def read(path):
    with Path(path).open("rb") as f: raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError("bytes")
    return json.loads(raw,object_pairs_hook=pairs)
def valid(reg):
    if type(reg)!=dict or set(reg)!={"schema","mode","dimensions","tasks"} or type(reg["schema"])!=int or reg["schema"]!=1 or reg["mode"]!="synthetic_offline": raise ValueError("registry schema")
    dim=reg["dimensions"]; tasks=reg["tasks"]
    if type(dim)!=list or not dim or len(dim)>16 or any(type(x)!=str or not re.fullmatch(r'[a-z][a-z0-9_]{0,31}',x) for x in dim) or len(set(dim))!=len(dim): raise ValueError("dimensions")
    if type(tasks)!=list or not 1<=len(tasks)<=MAX_TASKS: raise ValueError("task count")
    seen=set()
    for t in tasks:
        if type(t)!=dict or set(t)!={"id","op","dims","deps","attempts"}: raise ValueError("task fields")
        k=t["id"]; op=t["op"]; ds=t["deps"]; dt=t["dims"]; at=t["attempts"]
        if type(k)!=str or not k or len(k)>24 or not k.isascii() or not k.replace("-","").isalnum() or k in seen: raise ValueError("id")
        if type(op)!=str or op not in OPS or type(at)!=int or not 1<=at<=MAX_ATTEMPTS: raise ValueError("operation/attempts")
        if type(ds)!=list or len(ds)>MAX_TASKS or any(type(x)!=str or x not in seen for x in ds) or len(set(ds))!=len(ds): raise ValueError("dependencies must precede tasks; cycle/unknown")
        if type(dt)!=list or not dt or len(dt)>len(dim) or any(type(x)!=str or x not in dim for x in dt) or len(set(dt))!=len(dt): raise ValueError("task dimensions")
        seen.add(k)
    return tasks
def calculate(op, attempt):
    if op=="history":
        states=[6]
        for k in (1,2,1,2):states.append(max(0,states[-1]-k))
        return True,{"states":states,"terminal":states[-1]}
    if op=="information":
        data=bytes(range(256)); n=1
        for b in data:n=257*n+b+1
        q=n; result=[]
        while q>1:q,r=divmod(q-1,257);result.append(r)
        back=bytes(reversed(result))
        return q==1 and back==data,{"bytes":len(back),"sha256":hashlib.sha256(back).hexdigest()}
    if op=="counterfactual":
        return True,{"same_input":2,"model_x":max(0,2-1),"model_y":max(0,2-2)}
    if op=="backward":
        paths=list(itertools.product(range(3),repeat=3))
        feasible=[(sum(i*i for i in a),a) for a in paths if sum(a)>=4]
        c,a=min(feasible)
        return True,{"candidates":len(paths),"cost":c,"path":list(a)}
    if op=="fixed":
        f=[min(3,x+1) for x in range(4)]
        return True,{"point":[x for x in range(4) if f[x]==x],"two_cycle_only":all((x^1)^1==x and (x^1)!=x for x in range(2))}
    if op=="retry_demo": return attempt==2,{"example":"bounded_retry"}
    if op=="failure_demo": return False,{"example":"bounded_failure"}
    raise ValueError("operation")
def run(reg,budget,prior=None):
    tasks=valid(reg)
    if type(budget)!=int or not 0<=budget<=MAX_TOTAL: raise ValueError("budget")
    events=[] if prior is None else list(prior["events"])
    if len(events)+budget>MAX_TOTAL: raise ValueError("total budget")
    done={e["task"]:e["outcome"] for e in events}
    for _ in range(budget):
        ready=next((t for t in tasks if done.get(t["id"]) not in ("ok","failed") and all(done.get(d)=="ok" for d in t["deps"])),None)
        if ready is None:break
        task=ready["id"]; attempt=1+sum(e["task"]==task for e in events)
        ok,result=calculate(ready["op"],attempt)
        outcome="ok" if ok else "failed" if attempt>=ready["attempts"] else "retry"
        ev={"step":len(events)+1,"task":task,"try":attempt,"outcome":outcome,"data":result,"previous":events[-1]["sha256"] if events else digest(reg)}
        ev["sha256"]=digest(ev);events.append(ev);done[task]=outcome
    return {"schema":1,"registry_sha256":digest(reg),"events":events}
def save(path,obj):
    raw=canonical(obj)+b"\n"
    if len(raw)>MAX_BYTES:raise ValueError("bytes")
    target=Path(path)
    fd,temp=tempfile.mkstemp(prefix=".offline-",dir=target.parent)
    try:
        with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
        os.link(temp,target) # no overwrite; same local filesystem
        fd2=os.open(target.parent,os.O_RDONLY|getattr(os,"O_DIRECTORY",0))
        try:os.fsync(fd2)
        finally:os.close(fd2)
    finally:os.unlink(temp)
if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from verify import verify
    if len(sys.argv) not in (4,5):sys.exit("usage: runner.py registry.json steps new.json [previous.json]")
    reg=read(sys.argv[1]); prior=read(sys.argv[4]) if len(sys.argv)==5 else None
    if prior is not None:verify(reg,prior)
    out=run(reg,int(sys.argv[2]),prior);verify(reg,out);save(sys.argv[3],out)
    print(out["events"][-1]["sha256"] if out["events"] else out["registry_sha256"])
