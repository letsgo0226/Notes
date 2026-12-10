"""Independent contract checker. A successful receipt grants no deployment rights."""
import hashlib,json,re
LABELS=("history","gai","utt","udtm","umms","self")
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def require(v):
    if not v:raise ValueError("bootstrap verification failed")
def verify(manifest, program, result):
    require(type(manifest) is list and len(manifest)==6)
    require(type(result) is list and len(result)==4 and type(result[0]) is int and result[0]==1
            and result[1]==h(canon(manifest)) and result[2]==h(program))
    entries=result[3];require(type(entries) is list and len(entries)<=6)
    for i,(name,claim) in enumerate(zip(LABELS,manifest)):
        require(type(claim) is list and len(claim)==3 and claim[0]==name and claim[1] in ("evidence","unknown","no_solution"))
        origin=claim[2]
        if claim[1]=="evidence":
            require(type(origin) is str and re.fullmatch("[0-9a-f]{64}",origin) is not None)
        else:require(origin is None)
        if i>=len(entries):continue
        prior_ok=i==0 or entries[i-1][1]=="candidate"
        state=("self_pending" if i==5 else "unknown" if claim[1]=="unknown"
               else "reported_no_solution" if claim[1]=="no_solution"
               else "candidate" if prior_ok else "blocked")
        require(canon(entries[i])==canon([name,state,origin if state=="candidate" else None]))
    return {"generation":len(entries),"receipt_sha256":h(canon(result))}
