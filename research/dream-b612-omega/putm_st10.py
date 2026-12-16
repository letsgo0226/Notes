"""Kleene fixed point for the ST09 indexed language and a true tape quine."""
import json
from putm_st09 import pack, wrapper

def fixed(transform):
    # d(z,x): e=s(z,z); y=U(transform,e,0); return U(y,x,0).
    d=pack([[6,2,0,0],[0,3,transform],[0,4,0],[7,5,3,2,4],
            [7,6,5,1,4],[5,6]])
    return wrapper(d,d)

BLANK=-1
HEX=b"0123456789abcdef"

def rows_table(k, rows):
    if type(k) is not int or k<1 or type(rows) is not list: raise ValueError("table")
    m={}
    for v in rows:
        if type(v) is not list or len(v)!=2+3*k or any(type(i) is not int for i in v):
            raise ValueError("row")
        q=v[0]; read=tuple(v[1:1+k]); dest=v[1+k]
        write=tuple(v[2+k:2+2*k]); move=tuple(v[2+2*k:])
        if min(q,dest)<0 or any(x<BLANK for x in read+write) or any(d not in (-1,0,1) for d in move):
            raise ValueError("bad transition")
        if (q,read) in m: raise ValueError("nondeterminism")
        m[q,read]=dest,write,move
    return m

def simulate(k, rows, inputs, fuel):
    m=rows_table(k,rows)
    if type(fuel) is not int or fuel<0 or len(inputs)!=k: raise ValueError("fuel/tapes")
    tapes=[dict(enumerate(x)) for x in inputs]
    if any(type(v) is not int or v<0 for t in tapes for v in t.values()): raise ValueError("symbol")
    heads=[0]*k
    q=0
    for t in range(fuel+1):
        r=m.get((q,tuple(a.get(i,BLANK) for a,i in zip(tapes,heads))))
        if r is None or t==fuel:
            return ("halted" if r is None else "limit"),t,q,heads,tapes
        q,writes,moves=r
        for j,(x,d) in enumerate(zip(writes,moves)):
            i=heads[j]
            if x==BLANK:tapes[j].pop(i,None)
            else:tapes[j][i]=x
            heads[j]+=d

def canonical(rows):
    rows_table(2,rows)
    return json.dumps(sorted(rows),separators=(",",":")).encode().hex().encode()

def image(suffix,payload):
    if not isinstance(payload,bytes) or any(c not in HEX for c in payload):
        raise ValueError("payload must be lowercase ASCII hex")
    return canonical(suffix)+b"#"+payload

def compile_image(code):
    x,p=code.split(b"#")
    suffix=json.loads(bytes.fromhex(x.decode("ascii")))
    if image(suffix,p)!=code: raise ValueError("noncanonical image")
    n=len(p)
    loader=[[i,BLANK,BLANK,i+1,u,BLANK,1,0] for i,u in enumerate(p)]
    return loader+[[q+n,a,b,s+n,c,d,j,k] for q,a,b,s,c,d,j,k in suffix]

def copier():
    z=BLANK
    rows=[[0,z,z,1,z,z,-1,0],[1,z,z,2,z,z,1,0],[2,z,z,3,z,35,-1,1],
          [3,z,z,4,z,z,1,0],[4,z,z,5,z,z,0,0]]
    for h in HEX:
        rows.extend([[1,h,z,1,h,z,-1,0],[2,h,z,2,h,h,1,1],
                     [3,h,z,3,h,z,-1,0],[4,h,z,4,h,h,1,1]])
    return rows

def tape_quine():
    s=copier()
    return image(s,canonical(s))
