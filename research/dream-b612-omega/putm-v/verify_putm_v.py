import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parent
P="PUTM_ST_Omega.sh"
ASCII="PUTM_ST_Omega_V_ascii.sh"
R=random.Random(8072026)
HEX=b"0123456789abcdef"
IMAGE_SHA="31b81f1ae5f7675c13c0606998808ef1e3e96f08f42a257b63138f76d773cd58"

def app(path,*cmd,data=b"",shell="sh",locale="C"):
    return subprocess.check_output([shell,str(path),*cmd],input=data,
            timeout=8,cwd=path.parent,env={"LC_ALL":locale,"PATH":"/usr/bin:/bin"})

def fail(path,*cmd,data=b""):
    p=subprocess.run(["sh",str(path),*cmd],input=data,capture_output=True,timeout=8,
                     cwd=path.parent,env={"LC_ALL":"C","PATH":"/usr/bin:/bin"})
    assert p.returncode!=0,(cmd,p.stdout)

def obj(v):
    return hex(int.from_bytes(b"\1"+json.dumps(v,separators=(",",":")).encode(),"big"))

def native(n):
    return ("-" if n<0 else "")+f"{abs(n):b}"

def model(op,a,b):
    if op in ("mod","div") and b==0:return []
    if op in ("mod","div"):
        q=abs(a)//abs(b);q=-q if (a<0)!=(b<0) else q
        r=a-b*q
        return [native(q),native(r)] if op=="div" else [native(r)]
    return [native({"add":a+b,"sub":a-b,"mul":a*b}[op])]

def replay(k,rows,tapes,budget):
    tab={}
    for row in rows:
        q,*items=row;assert len(items)==1+3*k
        key=(q,tuple(items[:k]));assert key not in tab
        tab[key]=items[k:]
    ts=[dict(enumerate(t)) for t in tapes]
    pos=[0]*k
    state=0
    for step in range(budget+1):
        r=tab.get((state,tuple(t.get(i,-1) for t,i in zip(ts,pos))))
        if r is None or step==budget:
            return [int(r is not None),step,state,pos,[sorted([i,v] for i,v in t.items()) for t in ts]]
        state=r[0]
        for j in range(k):
            symbol=r[1+j]
            if symbol==-1:ts[j].pop(pos[j],None)
            else:ts[j][pos[j]]=symbol
            pos[j]+=r[1+k+j]

def unpack_image(code):
    word,payload=code.split(b"#")
    assert word==payload and set(word)<=set(HEX)
    rows=json.loads(bytes.fromhex(word.decode("ascii")))
    assert json.dumps(sorted(rows),separators=(",",":")).encode().hex().encode()==word
    k=len(payload);blank=-1
    loader=[[i,blank,blank,i+1,ch,blank,1,0] for i,ch in enumerate(payload)]
    relocated=[[q+k,a,b,n+k,x,y,d,e] for q,a,b,n,x,y,d,e in rows]
    return loader+relocated

def main():
    with tempfile.TemporaryDirectory(prefix="putm-isolated-") as t:
        d=Path(t);p=d/P;a=d/ASCII
        for x in (p,a):shutil.copyfile(ROOT/x.name,x)
        assert sorted(x.name for x in d.iterdir())==sorted((P,ASCII))
        for x in (p,a):
            alone=d/(x.name+".alone");alone.mkdir()
            isolated=alone/x.name
            x.rename(isolated)
            assert list(alone.iterdir())==[isolated]
            if x==p:p=isolated
            else:a=isolated
        print("Independent standalone replay:",flush=True)
        for x in (p,a):
            raw=x.read_bytes()
            assert raw.count(b"\n")==1 and raw.endswith(b"\n") and b"\0" not in raw and b"\r" not in raw
            if x==p:assert len(raw)<=2048
            else:assert raw.isascii()
            for shell,locale in itertools.product(("sh","dash","bash"),("C","C.UTF-8")):
                assert app(x,shell=shell,locale=locale)==raw,(shell,locale)
            print(x.name,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
            with tempfile.NamedTemporaryFile(dir=d) as regenerated:
                regenerated.write(app(x));regenerated.flush()
                assert app(Path(regenerated.name))==raw
            for chunk in (b"",b"\0",bytes(range(256)),R.randbytes(2048),raw):
                text=app(x,"encode",data=chunk).strip().decode()
                assert int(text,16)==int.from_bytes(b"\1"+chunk,"big")
                assert app(x,"decode",text)==chunk
            for arg in ("0","2","-1","1000"):fail(x,"decode",arg)

        cases=list(itertools.product(range(-5,6),repeat=2))
        cases += [(R.getrandbits(R.randrange(1,193))*R.choice([-1,1]),
                   R.getrandbits(R.randrange(1,193))*R.choice([-1,1])) for _ in range(35)]
        cases += [(2**256-1,1),(1,2**256-1),(-2**256,3),(2**256-1,-(2**128-5))]
        def trial(job):
            op,x,y=job
            out=json.loads(app(p,"calc",op,native(x),native(y)))
            assert out==model(op,x,y),(op,x,y,out)
        jobs=list(itertools.product(("add","sub","mul","div","mod"),cases))
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(trial,[(o,x,y) for o,(x,y) in jobs]))
        fail(p,"calc","add","102","1")
        assert app(p,"calc","mul","-000","-0001")==b'["0"]\n'
        for op in ("add","sub","mul","div","mod"):
            assert app(a,"calc",op,"-111101","10101")==app(p,"calc",op,"-111101","10101")
        print(f"{len(jobs)} signed binary arithmetic cases + malformed/negative-zero/ASCII parity PASS",flush=True)
        n=0
        for x in (p,a):
            for _ in range(24):
                rows=[[q,s,R.randrange(4),R.randrange(-1,3),R.randrange(-1,2)] for q in range(3)
                      for s in range(-1,3) if R.randrange(3)]
                tapes=[[R.randrange(3) for _ in range(6)]]
                f=R.randrange(32)
                assert json.loads(app(x,"tm",data=json.dumps([1,rows,tapes,f]).encode()))==replay(1,rows,tapes,f)
                n+=1
            code=app(x,"tmquine")
            assert len(code)==6333 and hashlib.sha256(code).hexdigest()==IMAGE_SHA
            rows=unpack_image(code);assert len(rows)==3235
            independent=replay(2,rows,[[],[]],15835)
            assert independent[:2]==[0,15835] and bytes(v for _,v in independent[-1][1])==code
            assert json.loads(app(x,"tm",data=json.dumps([2,rows,[[],[]],15835]).encode()))==independent
            assert replay(2,rows,[[],[]],15834)[0]==1
            dupe=[[0,0,1,0,0]]*2
            fail(x,"tm",data=json.dumps([1,dupe,[[0]],4]).encode())
            first,second=obj([1]),obj([4])
            for part,arg in ((first,43),(second,41),(second,0)):
                spec=app(x,"bind",part,hex(arg)).strip().decode()
                for inp in (0,1,47):
                    lhs=json.loads(app(x,"run",spec,hex(inp),"0","80"))
                    rhs=json.loads(app(x,"run",part,hex(arg),hex(inp),"80"))
                    assert lhs==rhs==[0,hex(arg if part==first else inp)]
            # F(e)=s(first,e) makes the actual, nontrivial index e its result.
            f=obj([2,[0,first],[1]])
            e=app(x,"fixed",f).strip().decode()
            p1=json.loads(app(x,"run",f,e,"0","80"))[1]
            assert e!=p1
            for v in ("0","15","ff"):
                assert json.loads(app(x,"run",e,v,"0","200"))==json.loads(app(x,"run",p1,v,"0","200"))==[0,e]
            # Identity transformer makes the diagonal computation diverge.
            e=app(x,"fixed",first).strip().decode()
            assert json.loads(app(x,"run",e,"0","0","100"))==[1]
            # Infinite finite-table leaf: preserves and scans right forever.
            always=obj([5,3,[[0,b,48,-1,0,b,48,-1,1,0,0] for b in (48,49,-1)]])
            assert json.loads(app(x,"run",always,"0","0","20"))==[1]
            # Universal table leaf uses input tapes without hard-coding output bits.
            copy=obj([5,3,[[0,b,48,-1,0,b,48,b,1,0,1] for b in (48,49)]])
            for val in ("0","1","2","a1"):
                assert json.loads(app(x,"run",copy,val,"0","80"))==[0,hex(int(val,16))]
        print(f"{n} differential TM traces; two exact blank-tape reconstructions; bounded specialization and fixed-point checks PASS")
if __name__=="__main__":main()
