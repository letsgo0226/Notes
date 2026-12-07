import hashlib,json,sys,zipfile
def check(ok):
    if not ok: raise ValueError("verification failed")
with zipfile.ZipFile(sys.argv[1]) as z:
    check(sorted(z.namelist())==["core.sh","sha256.txt","state.json"])
    check(sum(i.file_size for i in z.infolist())<=16384)
    b=z.read("state.json")
    check(hashlib.sha256(b).hexdigest().encode()==z.read("sha256.txt"))
    d=json.loads(b)
    n=len(d["nodes"])
    check(1<=n<=64)
    check(d=={"schema":"dora-net-v1","mode":"offline","nodes":list(range(n)),"edges":[[i,i+1] for i in range(n-1)]})
    c=z.read("core.sh")
    check(len(c)<=2048)
    check(c==open(sys.argv[2],"rb").read())
print("OK")
