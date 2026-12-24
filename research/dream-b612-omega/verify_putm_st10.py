import hashlib,random
from collections import defaultdict
from putm_st09 import run,pack
from putm_st10 import fixed,tape_quine,compile_image,simulate

# T(y) emits an adder specialized to y; x then yields y+x. Not a constant fixed point.
plus=pack([[3,1,3],[2,0],[4,0],[5,0]])
trans=pack([[0,1,plus],[6,2,1,0],[5,2]])
e=fixed(trans)
prog=run(trans,e)[1]
assert e!=prog
for x in range(100):
    assert run(e,x,fuel=1024)[:2]==run(prog,x,fuel=1024)[:2]==("halted",e+x)
const=pack([[0,0,pack([[0,0,42],[5,0]])],[5,0]])
assert run(fixed(const),123)[:2]==("halted",42)
assert run(fixed(pack([[4,0]])),fuel=127)==("limit",None,127)
assert run(fixed(pack([[5,0]])),fuel=127)==("limit",None,127)
assert run(fixed(3))[0]=="invalid"

def replay(rows,budget):
    table={(q,a,b):(n,c,d,x,y) for q,a,b,n,c,d,x,y in rows}
    assert len(table)==len(rows)
    a,b=defaultdict(lambda:-1),defaultdict(lambda:-1)
    x=y=q=0
    for t in range(budget+1):
        k=q,a[x],b[y]
        if k not in table: return t,bytes(v for _,v in sorted(b.items()) if v>=0)
        q,c,d,i,j=table[k]; a[x]=c;b[y]=d;x+=i;y+=j
    raise AssertionError("did not halt")

code=tape_quine()
rows=compile_image(code)
t,out=replay(rows,8*len(code))
s,steps,_,_,tapes=simulate(2,rows,[[],[]],8*len(code))
assert s=="halted" and steps==t and out==code and bytes(v for _,v in sorted(tapes[1].items()))==code
assert compile_image(out)==rows
assert simulate(2,rows,[[],[]],t-1)[0]=="limit"
try:compile_image(code.upper())
except ValueError:pass
else:raise AssertionError("noncanonical")
print(f"ST10: 104 fixed-point checks + 3 tape-image checks PASS; rows={len(rows)}, steps={t}, image={len(code)} B, SHA256={hashlib.sha256(code).hexdigest()}")
