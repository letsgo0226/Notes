"""Dispatch for the standalone PUTM_ST_Omega.sh reference."""
import sys
def signed(op,a,b):
    if op not in ("add","sub","mul","div","mod"):raise ValueError("operation")
    def split(s):
        return s.startswith("-"),s.removeprefix("-")
    na,a=split(a);nb,b=split(b)
    if op=="sub": op,nb="add",not nb
    if op=="add" and na!=nb:
        r=arithmetic("sub",a,b)
        if r["status"]=="negative":
            prev=r["steps"];r=arithmetic("sub",b,a);r["steps"]+=prev;na=nb
    else:r=arithmetic(op,a,b)
    if r["status"]=="ok":
        def fmt(v,n):return "-"+v if n and v!="0" else v
        r["value"]=fmt(r["value"], na if op in ("add","mod") else na!=nb)
        if op=="div":r["remainder"]=fmt(r["remainder"],na)
    return r

def cli(argv):
    if not argv:
        sys.stdout.write(SOURCE_QUINE);return
    c,*a=argv
    if c=="encode" and not a:print(hex(encode(sys.stdin.buffer.read())));return
    if c=="decode" and len(a)==1:sys.stdout.buffer.write(decode(int(a[0],16)));return
    if c=="rank" and not a:print(hex(rank(sys.stdin.buffer.read())));return
    if c=="unrank" and len(a)==1:sys.stdout.buffer.write(unrank(int(a[0],16)));return
    if c=="tmquine" and not a:
        code=tape_quine()
        status,_,_,_,t=simulate(2,compile_image(code),[[],[]],8*len(code))
        if status!="halted":raise RuntimeError("budget")
        sys.stdout.buffer.write(bytes(v for _,v in sorted(t[1].items())));return
    # Indexed commands and register values use hexadecimal, never Python eval.
    if c=="pack" and not a:print(hex(pack(json.load(sys.stdin))));return
    if c in ("bind","fixed","run"):
        v=list(map(lambda s:int(s,16),a))
        if c=="bind": print(hex(wrapper(*v)));return
        if c=="fixed": print(hex(fixed(*v)));return
        status,out,t=vmrun(*v)
        ans=[status,None if out is None else hex(out),t]
    elif c=="calc":ans=signed(*a)
    elif c=="tm":
        k,rows,inp,fuel=json.load(sys.stdin)
        ans=simulate(k,rows,inp,fuel)
        ans=[*ans[:4],[sorted(t.items()) for t in ans[4]]]
    else:raise ValueError("command")
    print(json.dumps(ans,separators=(",",":")))
