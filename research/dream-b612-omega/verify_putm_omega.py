import hashlib,json,random,subprocess
from pathlib import Path
from putm_st09 import pack
from putm_st10 import compile_image

root=Path(__file__).resolve().parent
reference=root/"PUTM_ST_Omega.sh"
compact=root/"PUTM_ST_Omega_compact.sh"

def shell(p,*args,data=b""):
    return subprocess.check_output(["sh",str(p),*args],input=data,timeout=5,cwd="/tmp",
                                   env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})

def tm_oracle(rows,tape,fuel):
    rows={(a,b):(c,d,e) for a,b,c,d,e in rows}
    t=dict(enumerate(tape));i=q=0
    for k in range(fuel+1):
        r=rows.get((q,t.get(i,-1)))
        if r is None or k==fuel:
            return ["halted" if r is None else "limit",k,q,[i],[sorted([j,v] for j,v in t.items())]]
        q,w,d=r
        if w==-1:t.pop(i,None)
        else:t[i]=w
        i+=d

prng=random.Random(808)
n=0
for p in (reference,compact):
    raw=p.read_bytes()
    assert raw.count(b"\n")==1 and shell(p)==raw
    assert all(c<128 for c in raw)
    print(p.name, len(raw), hashlib.sha256(raw).hexdigest())
    for s in [b"",b"\0",bytes(range(256)),prng.randbytes(2048),raw]:
        code=shell(p,"encode",data=s).decode().strip()
        assert int(code,16)==int.from_bytes(b"\1"+s,"big") and shell(p,"decode",code)==s
        n+=1
    vm=pack([[3,1,3],[2,0],[4,0],[5,0]])
    trans=pack([[0,1,vm],[6,2,1,0],[5,2]])
    fx=shell(p,"fixed",hex(trans)).decode().strip()
    fx_prime=json.loads(shell(p,"run",hex(trans),fx))[1]
    assert fx!=fx_prime
    for x in (0,1,7,48):
        for obj in (fx,fx_prime):
            assert json.loads(shell(p,"run",obj,hex(x)))[1]==hex(int(fx,16)+x);n+=1
    assert json.loads(shell(p,"run",hex(pack([[4,0]])),"0","0","a"))==["limit",None,10];n+=1
    # Same independent simulator for arbitrary raw single-tape machines.
    for i in range(20):
        rows=[[q,v,prng.randrange(3),prng.randrange(-1,2),prng.randrange(-1,2)]
              for q in (0,1) for v in (-1,0,1) if prng.randrange(4)]
        tape=[0,1,prng.randrange(2)]
        fuel=prng.randrange(40)
        assert json.loads(shell(p,"tm",data=json.dumps([1,rows,[tape],fuel]).encode()))==tm_oracle(rows,tape,fuel)
        n+=1
    code=shell(p,"tmquine")
    assert hashlib.sha256(code).hexdigest()=="31b81f1ae5f7675c13c0606998808ef1e3e96f08f42a257b63138f76d773cd58"
    rows=compile_image(code)
    state=json.loads(shell(p,"tm",data=json.dumps([2,rows,[[],[]],16000]).encode()))
    assert state[:2]==["halted",15835] and bytes(v for i,v in state[4][1])==code
    n+=1
assert compact.stat().st_size<=2048
def si(s):return ("-" if s<0 else "")+f"{abs(s):b}"
for a,b in [(-135,12),(135,-12),(-123,-8),(1,-2),(-1,1),(1,0),(0,1),(-8,0)]:
    for op in ("add","sub","mul","div","mod"):
        r=json.loads(shell(reference,"calc",op,si(a),si(b)));n+=1
        if not b and op in ("div","mod"):
            assert r["status"]=="division_by_zero";continue
        q=(abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)) if b else None
        v={"add":a+b,"sub":a-b,"mul":a*b,"div":q,"mod":a-b*q if q is not None else None}[op]
        assert r["status"]=="ok" and r["value"]==si(v),(a,b,op,r)
        if op=="div":assert r["remainder"]==si(a-b*q)
print(f"ST-Omega: 2 byte-exact shell quines + {n} independent CLI/semantics checks PASS")
