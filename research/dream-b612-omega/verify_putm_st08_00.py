import ast, hashlib, shlex, subprocess
from pathlib import Path
p=Path(__file__).with_name('PUTM_ST07C.sh')
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='7fd05a3d04e19be17d037355729e2b48cb25456d2050e8b1ab5f57c28b421b23'
assert subprocess.check_output(['sh',str(p)])==raw
src=ast.literal_eval(shlex.split(raw.decode())[4].rsplit(';exec(s)',1)[0][2:])
ns={'s':src,'__name__':'test'};exec(src,ns)
run=ns['run'];prefix=[1]*8+[2]
count=0
for d in (False,True):
 for k in range(1,10):
  for n in range(2**k):
   x=[int(c)+1 for c in format(n,'0%db'%k)]
   valid=k==9 and 1<=n<=256
   try:y=run(prefix+x if d else x,d)
   except (ValueError,KeyError):assert not valid,(d,k,n)
   else:assert valid and y==(x if d else prefix+x),(d,k,n,y)
   count+=1
assert count==2044
print('2044 exhaustive cases PASS')
