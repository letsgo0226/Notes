"""Independent numerical oracle; separately replay the exported transition map."""
import subprocess, json, random, sys
from pathlib import Path
import putm_st08b as core

def replay(rules, a, b):
    w=2*max(len(a),len(b))+2
    tape=[-1]+[int(x)+2*int(y) for x,y in zip(a.zfill(w)[::-1],b.zfill(w)[::-1])]+[-2]
    state, pos = (0,0),1
    for t in range(64*(w+2)**2):
        read=tape[pos]
        r=rules.get((state,read))
        if r is None:
            return state[0],[(sum(((x>>k)&1)*2**j for j,x in enumerate(tape[1:-1]))) for k in (0,2)],t
        state,tape[pos],d=r
        assert d in (-1,0,1)
        pos+=d
        assert 0<=pos<len(tape)
    raise AssertionError("did not stop")

def main():
    n=0;r=random.Random(812)
    pairs=[(a,b) for a in range(24) for b in range(24)]
    pairs += [(r.getrandbits(48),r.getrandbits(r.randrange(1,49))) for _ in range(48)]
    pairs += [(0,0),(0,1),(2**64-1,1),(1,2**64-1),(2**64-1,2**64-1)]
    for a,b in pairs:
        aa,bb=f"{a:b}",f"{b:b}"
        for op in ("add","sub","mul","div","mod"):
            out=core.arithmetic(op,aa,bb)
            st,(rr,qq),steps=replay(core.table("div" if op=="mod" else op),aa,bb)
            assert out["status"]==st and out["steps"]==steps,(a,b,op,out,st)
            if op=="sub" and a<b: assert st=="negative"
            elif op in ("div","mod") and b==0: assert st=="division_by_zero"
            else:
                assert st=="ok"
                v={"add":lambda:a+b,"sub":lambda:a-b,"mul":lambda:a*b,"div":lambda:a//b,"mod":lambda:a%b}[op]()
                assert int(out["value"],2)==v==(rr if op=="mod" else qq),(a,b,op,out)
                if op=="div": assert int(out["remainder"],2)==rr==a%b and a==b*qq+rr
            n+=1
    assert core.arithmetic("mul","110","001",0)=={"status":"limit","steps":0}
    p=Path(__file__).with_name("putm_st08b.py")
    out=json.loads(subprocess.check_output([sys.executable,str(p),"div","00101","10"]))
    assert out["value"]=="10" and out["remainder"]=="1"
    assert subprocess.run([sys.executable,str(p),"add","2","1"],capture_output=True).returncode!=0
    print(f"ST08-B: {n} arithmetic cases + 3 boundary/CLI checks PASS")
if __name__=="__main__": main()
