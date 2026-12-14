"""Independent audit by dense-tape replay; has no dependency on core.py."""
import hashlib,json
def canon(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
def sha(obj):return hashlib.sha256(canon(obj)).hexdigest()
def audit(machine,envelope):
    if type(envelope)!=dict or set(envelope)!={"schema","unit","machine_sha256","config"} or type(envelope["schema"])!=int or envelope["schema"]!=1:
        raise ValueError("envelope schema")
    if envelope["machine_sha256"]!=sha(machine):
        raise ValueError("machine hash")
    config=envelope["config"]
    if type(config)!=list or len(config)!=5 or type(config[2])!=int or not 0<=config[2]<=512:
        raise ValueError("config")
    steps=config[2]
    q,initial,rows=machine
    tape=list("_"*512+initial.ljust(257,"_")+"_"*512)
    i=512
    for _ in range(steps):
        match=[r for r in rows if (r[0],r[1])==(q,tape[i])]
        if len(match)!=1:raise ValueError("step after halt or ambiguous")
        _,_,q,tape[i],d=match[0];i+=d
    status="budget" if any(r[:2]==[q,tape[i]] for r in rows) else "halt"
    expected=[q,i-512,steps,[[j-512,s] for j,s in enumerate(tape) if s!="_"],status]
    if canon(expected)!=canon(config):raise ValueError("replay differs")
    return sha(envelope)
