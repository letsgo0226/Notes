import hashlib
import json
import os
import random
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path(__file__).resolve().with_name("PUTM_ST_Omega_Pure.sh")
IMAGE_SHA = "31b81f1ae5f7675c13c0606998808ef1e3e96f08f42a257b63138f76d773cd58"

def binary(n):
    return ("-" if n < 0 else "") + f"{abs(n):b}"

def oracle(op, a, b):
    if op in ("div", "mod"):
        if b == 0:
            return []
        sign = -1 if (a < 0) != (b < 0) else 1
        q = sign * (abs(a) // abs(b))
        r = a - b*q
        assert abs(r) < abs(b) and a == b*q + r
        return list(map(binary, (q,r) if op == "div" else (r,)))
    return [binary({"add": a+b, "sub": a-b, "mul": a*b}[op])]

def number(expr):
    data = json.dumps(expr, separators=(",",":")).encode("ascii")
    return hex(int.from_bytes(b"\1"+data,"big"))

def emulate(k, rows, initial, budget, trace=False):
    # Independent sparse tape. Blank is absence, not a stored symbol.
    instructions = {}
    for row in rows:
        key = tuple(row[:k+1])
        assert key not in instructions and len(row) == 2+3*k
        instructions[key] = row[k+1:]
    places = [0]*k
    tape = [{i:x for i,x in enumerate(t)} for t in initial]
    pc = 0
    visits = []
    for step in range(budget+1):
        key = (pc, *(tape[j].get(places[j],-1) for j in range(k)))
        if trace:
            visits.append(key)
        row = instructions.get(key)
        if row is None or step == budget:
            return [int(row is not None), step, pc, places,
                    [sorted([i,v] for i,v in t.items()) for t in tape]], visits
        pc = row[0]
        for j in range(k):
            pos = places[j]
            if row[1+j] == -1:
                tape[j].pop(pos, None)
            else:
                tape[j][pos] = row[1+j]
            places[j] += row[1+k+j]

def render_arithmetic(op,result):
    limited, _, pc, _, tapes = result
    assert not limited and 1000 <= pc <= 1004
    if pc == 1004:
        return []
    columns = [v for _,v in tapes[0] if 0 <= v < 16]
    def read(track, negative):
        n = sum(((col >> track)&1) * 2**i for i,col in enumerate(columns))
        return binary(-n if negative else n)
    a = read(2, (pc-1000)&2)
    b = read(0, (pc-1000)&1)
    return [a,b] if op=="div" else [b if op=="mod" else a]

def main():
    r = random.Random(48974)
    with tempfile.TemporaryDirectory(prefix="pure-quine-") as t:
        t=Path(t)
        p=t/P.name
        shutil.copyfile(P,p)
        assert list(t.iterdir()) == [p]
        def raw(*arg,data=b"",shell="sh",loc="C",path=p):
            args=([shell,"-f"] if shell in ("bash","zsh") else [shell])+[str(path),*arg]
            return subprocess.check_output(args,input=data,cwd=t,timeout=30,
                   env={"PATH":"/usr/bin:/bin","LC_ALL":loc})
        def call(*arg,data=b""):return json.loads(raw(*arg,data=data))
        def invalid(*arg,data=b""):
            q=subprocess.run(["sh",str(p),*arg],input=data,cwd=t,timeout=20,capture_output=True,
                             env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
            assert q.returncode != 0
        src=p.read_bytes()
        assert src.endswith(b"\n") and src.count(b"\n")==1 and all(32<=x<127 for x in src[:-1])
        print(len(src),"bytes, ASCII and one LF; SHA-256",hashlib.sha256(src).hexdigest(),flush=True)
        combos=0
        for shell in ("dash","bash","sh","zsh"):
            if not shutil.which(shell):continue
            for loc in ("C","C.UTF-8","zh_TW.UTF-8"):
                assert raw(shell=shell,loc=loc)==src
                assert json.loads(raw("calc","div","-1001","10",shell=shell,loc=loc))==["-100","-1"]
                combos+=1
        rebuilt=t/"rebuilt.sh";rebuilt.write_bytes(raw())
        assert raw(path=rebuilt)==src
        print(combos,"shell/locale combinations; second quine generation passed",flush=True)
        for b in (b"",b"\0",bytes(range(256)),r.randbytes(8192),src):
            z=raw("encode",data=b).strip().decode("ascii")
            assert int(z,16)==int.from_bytes(b"\1"+b,"big") and raw("decode",z)==b
        for z in ("0","2","-a","200"):invalid("decode",z)
        for args in [("add","-","1"),("mul","10e","1"),("pow","1","1"),("div","+1","1")]:
            invalid("calc",*args)
        assert call("calc","mul","-000","-1")==["0"]
        assert call("calc","add","-101","-101")==["-1010"]

        pairs=[(a,b) for a in range(-6,7) for b in range(-6,7)]
        pairs += [(r.getrandbits(r.randrange(1,193))*r.choice([-1,1]),
                   r.getrandbits(r.randrange(1,193))*r.choice([-1,1])) for _ in range(40)]
        pairs += [(2**384-1,2**191+1),(-2**384,2**127-5),(1,2**383+3),(-1,0)]
        ops=("add","sub","mul","div","mod")
        def arith(task):
            op,a,b=task
            got=call("calc",op,binary(a),binary(b))
            assert got==oracle(op,a,b),(op,a,b,got)
        jobs=[(op,a,b) for op in ops for a,b in pairs]
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(arith,jobs))
        print(len(jobs),"signed cases to 385 bits passed; bad input and negative-zero cases passed",flush=True)

        # Same finite transition table for all bit widths and input signs.
        repeats=0
        for op in ops:
            base=call("machine",op,"1","1")[1]
            for a,b in [(0,0),(1,2),(-37,11),(147,-23),(-(2**90-5),2**9+1)]:
                packet=call("machine",op,binary(a),binary(b))
                assert packet[1]==base
                got,_=emulate(*packet)
                assert render_arithmetic(op,got)==oracle(op,a,b)
                assert call("tm",data=json.dumps(packet).encode())==got
                if got[1]:
                    packet[3]=got[1]-1
                    assert emulate(*packet)[0][0]==1
                repeats+=1

        for op in ("mul","div"):
            pck=call("machine",op,"101101","1011")
            full,visited=emulate(*pck,trace=True)
            loopkey=next(key for key in visited[8:] if visited.count(key)>1)
            pck[1]=[row for row in pck[1] if tuple(row[:2])!=loopkey]
            bad,_=emulate(*pck)
            assert bad[1]<full[1] and bad[2]<1000
        print(repeats,"independent arithmetic-table replays; width/sign invariance and two loop-edge deletion counterexamples passed",flush=True)

        n=0
        for k in (1,2,3):
            for _ in range(12):
                rowset=[]
                import itertools
                for q in range(2):
                    for u in itertools.product((-1,0,1),repeat=k):
                        if r.randrange(3):rowset.append([q,*u,r.randrange(3),*[r.randrange(-1,2) for _ in u],*[r.randrange(-1,2) for _ in u]])
                packet=[k,rowset,[[r.randrange(2) for _ in range(4)] for _ in range(k)],r.randrange(42)]
                assert call("tm",data=json.dumps(packet).encode())==emulate(*packet)[0]
                n+=1
        invalid("tm",data=b'[1,[[0,0,1,0,0],[0,0,1,0,0]],[[0]],8]')
        image=raw("tmquine")
        assert len(image)==6333 and hashlib.sha256(image).hexdigest()==IMAGE_SHA
        word,payload=image.split(b"#")
        assert word==payload
        suffix=json.loads(bytes.fromhex(word.decode("ascii")))
        off=len(payload)
        loader=[[i,-1,-1,i+1,v,-1,1,0] for i,v in enumerate(payload)]
        rows=loader+[[q+off,a,b,u+off,x,y,j,k] for q,a,b,u,x,y,j,k in suffix]
        packet=[2,rows,[[],[]],15835]
        v,_=emulate(*packet)
        assert len(rows)==3235 and v[:2]==[0,15835] and bytes(x for _,x in v[-1][1])==image
        assert call("tm",data=json.dumps(packet).encode())==v
        packet[3]-=1
        assert emulate(*packet)[0][0]==1
        first=number([1]);second=number([4])
        for code in (first,second):
            for a in (0,1,2**72):
                z=raw("bind",code,hex(a)).strip().decode()
                for b in (0,9,2**50):
                    assert call("run",z,hex(b),"0","80")==call("run",code,hex(a),hex(b),"80")==[0,hex(a if code==first else b)]
        transformer=number([2,[0,first],[1]])
        e=raw("fixed",transformer).strip().decode()
        p1=call("run",transformer,e,"0","80")[1]
        assert p1!=e
        for a in ("0","15","deadbeef"):
            assert call("run",e,a,"0","100")==call("run",p1,a,"0","100")==[0,e]
        diverger=raw("fixed",first).strip().decode()
        assert call("run",diverger,"0","0","100")==[1]
        # Finite table uses the indexed interface without replacing the result.
        copier=number([5,3,[[0,x,48,-1,0,x,48,x,1,0,1] for x in (48,49)]])
        assert call("run",copier,"feed","0","100")==[0,"0xfeed"]
        print(n,"general TM traces plus Gödel, s-m-n, Kleene and blank-tape exact reconstruction passed")
if __name__=="__main__":main()
