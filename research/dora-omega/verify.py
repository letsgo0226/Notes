import hashlib,itertools,json,pathlib,subprocess
p=pathlib.Path(__file__).with_name("core.sh")
b=p.read_bytes()
def run(*a):
    return subprocess.check_output(["sh",str(p),*map(str,a)],timeout=5)
assert len(b)<=2048 and run()==b
A={"wait":0,"dialogue":1,"support":2}
for s in range(9):
    for t in range(1,7):
        best=None
        for seq in itertools.product(A,repeat=t):
            x=s; cost=0
            for a in seq:
                x=max(0,x-A[a]);cost+=x
            if x==0:
                v=(cost,seq)
                if best is None or v<best:best=v
        r=json.loads(run(s,t))
        assert r=={"schema":"dora-v1","scenario":s,"horizon":t,"solution":None if best is None else [best[0],list(best[1])],"model":"synthetic","core_sha256":hashlib.sha256(b).hexdigest()}
print("OK: 54 scenarios, quine, SHA-256, exhaustive optimum")
