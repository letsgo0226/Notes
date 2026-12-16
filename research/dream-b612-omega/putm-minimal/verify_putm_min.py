from pathlib import Path
import hashlib,itertools,json,random,shutil,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
NAMES=("PUTM_ST_Omega_Pure_Minimal.sh","PUTM_ST_Omega_Pure_Minimal_Tape.sh")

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

def G(w):
    return hex(int.from_bytes(b"\1"+w,"big"))

def qrows(image):
    x,word=image.split(b"#")
    assert x==word and x==bytes.fromhex(x.decode()).hex().encode()
    keys=bytes.fromhex(x.decode())
    assert keys==bytes([253,255,35,253,255])
    alphabet=[-1,256,*b"0123456789abcdef"]
    boot=list(x)+[256,256]
    out=[[i,-1,-1,i+1,c,-1,1 if i<len(boot)-1 else 0,0] for i,c in enumerate(boot)]
    for q,k in enumerate(keys,len(boot)):
        for a in alphabet:
            if k==253:
                out.append([q,a,-1,q+1 if a==-1 else q,a,-1,1 if a==-1 else -1,0])
            elif k==255 and a!=-1:
                out.append([q,a,-1,q+1 if a==256 else q,a,-1 if a==256 else a,1,0 if a==256 else 1])
            elif k<253:
                out.append([q,a,-1,q+1,a,k,0,1])
    return out

def main():
    r=random.Random(1770)
    with tempfile.TemporaryDirectory(prefix="putm-min-verifier-") as td:
        d=Path(td);p=[]
        for n in NAMES:
            dest=d/n.removesuffix(".sh");dest.mkdir();path=dest/n;shutil.copyfile(ROOT/n,path)
            assert list(dest.iterdir())==[path]
            p.append(path)
        def cli(core,*a,data=b"",shell="sh",loc="C"):
            start=[shell,"-f"] if shell in ("bash","zsh") else [shell]
            return subprocess.check_output(start+[str(core),*a],input=data,cwd=core.parent,timeout=18,
                                           env={"PATH":"/usr/bin:/bin","LC_ALL":loc})
        def j(core,*a,data=b""):return json.loads(cli(core,*a,data=data))
        def err(core,*a):
            p=subprocess.run(["sh",str(core),*a],cwd=core.parent,capture_output=True,timeout=5,
                             env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
            assert p.returncode!=0,(core,a,p.stdout)

        count=0
        for core in p:
            b=core.read_bytes()
            assert b.endswith(b"\n") and b.count(b"\n")==1 and all(32<=c<127 for c in b[:-1])
            for sh,loc in itertools.product(("sh","dash","bash","zsh"),("C","C.UTF-8","zh_TW.UTF-8")):
                if not shutil.which(sh):continue
                assert cli(core,shell=sh,loc=loc)==b
                count+=1
            q=d/(core.name+".second");q.write_bytes(cli(core))
            assert cli(q)==b
            print(core.name,len(b),hashlib.sha256(b).hexdigest(),flush=True)
            for w in (b"",b"\0",bytes(range(256)),r.randbytes(4097),b):
                got=cli(core,"encode",data=w).strip().decode()
                assert got==G(w) and cli(core,"decode",got)==w
            for bad in ("0","2","x","-1","1gg","11"):
                err(core,"decode",bad)
            err(core,"bind","-1","0")
            err(core,"calc","add","not-bits","1")
        print(count,"shell/locale exact reconstructions plus second generation passed",flush=True)

        ops=("add","sub","mul","div","mod")
        pairs=list(itertools.product(range(-5,6),repeat=2))
        pairs += [(r.getrandbits(i)*r.choice([-1,1]),r.getrandbits(max(1,i//2))*r.choice([-1,1])) for i in (7,17,34,67,122,193,301,385)]
        pairs += [(2**384-1,2**127+5),(2**195-1,-1),(-1,0),(0,1)]
        work=[(p[0],o,x,y) for o in ops for x,y in pairs]
        work += [(p[1],o,x,y) for o in ops for x,y in pairs[::7]]
        def check(v):
            core,o,x,y=v
            assert j(core,"calc",o,binary(x),binary(y))==oracle(o,x,y),v
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(check,work))
        print(len(work),"signed arithmetic CLI cases, to 385 bits, passed",flush=True)

        tabcases=tms=0
        for core in p:
            for o in ops:
                base=None
                for a,b in [(0,0),(-37,11),(147,-23),(-(2**90-5),2**9+1)]:
                    pkt=j(core,"machine",o,binary(a),binary(b))
                    if base is None:base=pkt[1]
                    assert pkt[1]==base
                    v,_=emulate(*pkt)
                    assert render_arithmetic(o,v)==oracle(o,a,b)
                    assert j(core,"tm",data=json.dumps(pkt).encode())==v
                    tabcases+=1
            for k in (1,2):
                for trial in range(10):
                    rows=[[q,*ss,r.randrange(3),*[r.randrange(-1,2) for _ in ss],*[r.randrange(-1,2) for _ in ss]]
                          for q in range(2) for ss in itertools.product((-1,0,1),repeat=k) if r.randrange(3)]
                    pkt=[k,rows,[[r.randrange(2) for _ in range(4)] for __ in range(k)],r.randrange(30)]
                    assert j(core,"tm",data=json.dumps(pkt).encode())==emulate(*pkt)[0]
                    tms+=1
            image=cli(core,"tmquine")
            assert image==b"fdff23fdff#fdff23fdff"
            rows=qrows(image)
            v,_=emulate(2,rows,[[],[]],128)
            assert v[0]==0 and bytes(x for _,x in v[-1][1])==image
            assert qrows(bytes(x for _,x in v[-1][1]))==rows
            assert j(core,"tm",data=json.dumps([2,rows,[[],[]],v[1]]).encode())==v
            assert emulate(2,rows,[[],[]],v[1]-1)[0][0]==1
            # Remove one loader edge: a blank-input machine cannot output its image.
            assert not emulate(2,rows[1:],[[],[]],128)[0][-1][1]
            print("recipe-image reconstruction:",len(image),"bytes",len(rows),"rows",v[1],"moves",flush=True)
            first,second=G(b"x"),G(b"y")
            for index in (first,second):
                for a in (0,9,2**77):
                    spec=cli(core,"bind",index,hex(a)).strip().decode()
                    for b in (0,2,2**90-1):
                        z=j(core,"run",spec,hex(b),"0","100")
                        assert z==j(core,"run",index,hex(a),hex(b),"100")==[0,hex(a if index==first else b)]
            f=G(first[2:].encode()+b".x.s")
            e=cli(core,"fixed",f).strip().decode()
            g=j(core,"run",f,e,"0","100")[1]
            assert g!=e
            for b in ("0","1","1234"):
                assert j(core,"run",g,b,"0","100")==j(core,"run",e,b,"0","100")==[0,e]
            d0=cli(core,"fixed",first).strip().decode()
            assert j(core,"run",d0,"0","0","100")==[1]
            leaf=G(b"t"+json.dumps([3,[[0,x,48,-1,0,x,48,x,1,0,1] for x in (48,49)]],separators=(",",":")).encode())
            run=cli(core,"bind",leaf,"a5").strip().decode()
            assert j(core,"run",run,"0","0","b")==[1]
            assert j(core,"run",run,"0","0","c")==[0,"0xa5"]
        print(tabcases,"arithmetic table replays (constant table across widths/signs);",tms,"general TM traces",flush=True)

        def plan(op,*a,data=b""):
            pkt=j(p[1],"plan",op,*a,data=data)
            v,_=emulate(*pkt)
            assert v[0]==0 and j(p[1],"tm",data=json.dumps(pkt).encode())==v
            return bytes(c for _,c in v[-1][1])
        b=r.randbytes(256)
        assert plan("encode",data=b)==b"\1"+b and plan("decode",G(b))==b
        a,p0=b"1abc",G(b"x")[2:].encode()
        assert plan("bind","0x"+p0.decode(),"0x"+a.decode())==b"\1"+p0+b"."+a+b".x.u"
        f0=G(p0+b".x.s")
        doc=plan("fixed",f0)
        assert doc==b"\1"+f0[2:].encode()+b".x.x.s.0.u.y.0.u"
        d=hex(int.from_bytes(doc,"big"))
        e=hex(int.from_bytes(plan("bind",d,d),"big"))
        assert cli(p[1],"fixed",f0).strip().decode()==e
        print("5 independent tape-plan replays: Gödel, inverse, binding and both diagonal constructors",flush=True)
if __name__=="__main__":main()
