import subprocess,json,hashlib,itertools
from pathlib import Path
p=Path(__file__).with_name("Dream_B612_ST03.sh")
def run(*args,data=b""):
 return subprocess.check_output(["sh",str(p),*args],input=data)
raw=p.read_bytes()
assert len(raw)<=2048 and run()==raw
assert hashlib.sha256(raw).hexdigest()=="4b3f187683cd74c06cf66b6fe67c1a74e5fb5cc5d0fec0f6abee041f7e1833cf"
assert run("decode",data=run("self"))==raw
def check(mode,z):return json.loads(run(mode,data=json.dumps(z).encode()))
for a,b,c,d in itertools.product(range(-1,2),repeat=4):
 A=[[a,b],[c,d]]
 assert check("higher",A)==(a*a+b*c==a and a*b+b*d==b and c*a+d*c==c and c*b+d*d==d)
 for x,y in [(1,0),(0,1),(1,1)]:
  assert check("fixed",[A,[x,y]])==(a*x+b*y==x and c*x+d*y==y)
assert check("higher",[[1,0],[0,0]])
assert not check("higher",[[2,0],[0,1]])
assert check("fixed",[[[2,0],[0,1]],[0,1]])
assert run("decode",data=run("encode",data=b'[["1/2"]]'))==b'[["1/2"]]'
print("PASS: 81 higher and 243 vector checks; quine, hash, encoding")
