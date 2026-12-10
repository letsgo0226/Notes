"""Universal indexed register language with bounded interpreter and s-m-n.

Registers are naturals; absent registers are zero. Inputs fill r0,r1.
PC is zero-based. No decoded instruction invokes Python or a shell.
"""
from putm_st08c import encode, decode

# 0: const(dst,n); 1: copy(dst,src); 2: inc(reg); 3: jzdec(reg,zero_pc);
# 4: jump(pc); 5: return(reg); 6: bind(dst,program_reg,arg_reg);
# 7: call(dst,program_reg,arg0_reg,arg1_reg).
ARITY = (2,2,1,2,1,1,3,4)

def pack(p):
    if type(p) is not list or not p: raise ValueError("empty program")
    for row in p:
        if type(row) is not list or not row or any(type(n) is not int or n<0 for n in row):
            raise ValueError("instruction")
        o, *a = row
        if o>=len(ARITY) or len(a)!=ARITY[o] or o==3 and a[1]>=len(p) or o==4 and a[0]>=len(p):
            raise ValueError("opcode, arity or target")
    out=bytearray()
    for row in p:
        for n in row:
            while n>=128:
                out.append((n&127)|128)
                n >>= 7
            out.append(n)
    return encode(bytes(out))

def unpack(z):
    nums=[]; n=shift=0
    for c in decode(z):
        n |= (c&127)<<shift
        if c&128: shift+=7
        else:
            nums.append(n); n=shift=0
    if shift: raise ValueError("truncated integer")
    p=[]; i=0
    while i<len(nums):
        op=nums[i]
        if op>=len(ARITY): raise ValueError("opcode")
        k=i+1+ARITY[op]
        p.append(nums[i:k]);i=k
    if pack(p)!=z: raise ValueError("noncanonical program")
    return p

def wrapper(p,a):
    # s is total on naturals, even when p is not an executable index.
    return pack([[1,1,0],[0,0,a],[0,2,p],[7,3,2,0,1],[5,3]])

def run(p,a=0,b=0,fuel=256):
    if any(type(x) is not int or x<0 for x in [p,a,b,fuel]): raise ValueError("natural expected")
    frames=[]
    reg={0:a,1:b}
    pc=0
    for step in range(fuel):
        try:
            if pc==0:p=unpack(p) if type(p) is int else p
            if pc>=len(p):return "invalid",None,step
            op,*v=p[pc]
        except (ValueError,TypeError,OverflowError,RecursionError):return "invalid",None,step
        pc+=1
        def r(k):return reg.get(k,0)
        if op==0:reg[v[0]]=v[1]
        elif op==1:reg[v[0]]=r(v[1])
        elif op==2:reg[v[0]]=r(v[0])+1
        elif op==3:
            if r(v[0]):reg[v[0]]=r(v[0])-1
            else:pc=v[1]
        elif op==4:pc=v[0]
        elif op==5:
            val=r(v[0])
            if not frames:return "halted",val,step+1
            p,pc,reg,dst=frames.pop();reg[dst]=val
        elif op==6:reg[v[0]]=wrapper(r(v[1]),r(v[2]))
        elif op==7:
            frames.append((p,pc,reg,v[0]))
            p,pc,reg=r(v[1]),0,{0:r(v[2]),1:r(v[3])}
    return "limit",None,fuel
