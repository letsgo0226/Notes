import ast,shlex,subprocess,random
from pathlib import Path
p=Path(__file__).with_name('PUTM_ST08A.sh');raw=p.read_bytes()
assert len(raw)<=2048 and subprocess.check_output(['sh',str(p)])==raw
s=ast.literal_eval(shlex.split(raw.decode())[4].rsplit(';exec(s)',1)[0][2:]);ns={'s':s,'__name__':'test'};exec(s,ns)
r=random.Random(8)
for a,b in [(a,b) for a in range(64) for b in range(64)]+[(r.getrandbits(256),r.getrandbits(256)) for _ in range(256)]:
 n=max(a.bit_length(),b.bit_length());x=[1+2*((a>>i)&1)+((b>>i)&1) for i in range(n)]
 y=ns['run'](x);assert len(y)==n+1 and sum(v<<i for i,v in enumerate(y))==a+b
print('4352 additions PASS; quine PASS')
