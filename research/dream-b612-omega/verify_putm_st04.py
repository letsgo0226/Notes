import ast,shlex,sys,subprocess,itertools
from pathlib import Path
from fractions import Fraction
p=Path(__file__).with_name('PUTM_ST04.sh');raw=p.read_bytes();assert len(raw)<=2048 and subprocess.check_output(['sh',str(p)])==raw
s=ast.literal_eval(shlex.split(raw.decode())[4].rsplit(';exec(s)',1)[0][2:]);ns={'s':s};exec(s.split('a=sys.argv[1:]')[0],ns)
B,M,G,D,U=(ns[k] for k in ('B','M','G','D','U'));f=lambda x:format(x,'b')
for a,b in itertools.product(range(16),repeat=2):assert int(M(f(a),f(b)),2)==a*b
for a,b,c,d in itertools.product(range(4),range(1,5),range(4),range(1,5)):
 assert Fraction(int(B(M(f(a),f(d)),M(f(c),f(b))),2),int(M(f(b),f(d)),2))==Fraction(a,b)+Fraction(c,d)
for w in [b'',*map(bytes,([i] for i in range(256))),b'Cosmic Love',bytes(range(256))]:
 n=1
 for v in w:n=257*n+v+1
 assert int(G(w),2)==n and D(G(w))==w
assert U({(0,1):(1,2,1)},[1],2)==(1,[2])
print('PASS: 256 products, 256 rational sums, 259 codecs, 1 TM, quine and size')
