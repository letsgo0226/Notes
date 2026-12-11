from pathlib import Path
import subprocess,sys,json,itertools,hashlib
p=Path(__file__).with_name("core.py")
raw=p.read_bytes()
assert len(raw)<=2048
out=subprocess.check_output([sys.executable,str(p)])
# Semantic reconstruction: Python repr may differ from initial literal spelling.
assert subprocess.check_output([sys.executable,"-c",out.decode()])==out
for n in range(1,5):
    for seq in itertools.product(range(1,4),repeat=n):
        r=json.loads(subprocess.check_output([sys.executable,str(p),*map(str,seq)]))
        assert r["dimension"]==len(set(seq))
assert json.loads(subprocess.check_output([sys.executable,str(p),"1","2","2"]))["dimension"]==2
print(hashlib.sha256(raw).hexdigest())
