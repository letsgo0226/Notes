import ast, hashlib, json, random, shlex, subprocess, sys
from pathlib import Path
p=Path(__file__).with_name('PUTM_ST07C.sh')
raw=p.read_bytes()
assert len(raw)==1551 and hashlib.sha256(raw).hexdigest()=='7fd05a3d04e19be17d037355729e2b48cb25456d2050e8b1ab5f57c28b421b23'
assert subprocess.check_output(['sh',str(p)])==raw
src=ast.literal_eval(shlex.split(raw.decode())[4].rsplit(';exec(s)',1)[0][2:])
ns={'s':src,'__name__':'test'};exec(src,ns)
run=ns['run']
def bits(n):return [int(c)+1 for c in format(n,'09b')]
r=random.Random(707)
for seq in [[],*[[i] for i in range(1,257)],*[[r.randrange(1,257) for _ in range(r.randrange(2,20))] for _ in range(256)]]:
 x=sum(map(bits,seq),[]); y=bits(1)+x
 assert run(x,False)==y and run(y,True)==x
for d,x in [(False,bits(0)),(False,bits(257)),(False,bits(511)),(False,[1]),(False,[0]),(True,[]),(True,bits(2)),(True,bits(1)+bits(0)),(True,bits(1)+bits(257)),(True,bits(1)+[2])]:
 try:run(x,d)
 except (ValueError,KeyError):continue
 raise AssertionError((d,x))
print('513 round trips; 10 invalid cases; byte-exact quine; SHA-256 PASS')
