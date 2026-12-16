import ast,shlex,subprocess,json,itertools,hashlib
from pathlib import Path
from fractions import Fraction
p=Path(__file__).with_name('PUTM_ST05V.sh');raw=p.read_bytes();assert len(raw)<=2048 and subprocess.check_output(['sh',str(p)])==raw
s=ast.literal_eval(shlex.split(raw.decode())[4].rsplit(';exec(s)',1)[0][2:]);ns={'s':s};exec(s.split('a=sys.argv[1:]')[0],ns)
B,M,G,D,U,f=(ns[k] for k in ('B','M','G','D','U','f'))
for a,b in itertools.product(range(16),repeat=2):assert int(M(f(a),f(b)),2)==a*b
for a,b,c,d in itertools.product(range(4),range(1,5),range(4),range(1,5)):
 assert Fraction(int(B(M(f(a),f(d)),M(f(c),f(b))),2),int(M(f(b),f(d)),2))==Fraction(a,b)+Fraction(c,d)
for w in [b'',*map(bytes,([i] for i in range(256))),b'Cosmic Love',bytes(range(256))]:
 n=1
 for v in w:n=257*n+v+1
 assert int(G(w),2)==n and D(G(w))==w
for mode,z,out in [('compose',[1,2,1,3],['exp','-','101','110']),('solution',[1,2],['exp','-','1','10']),('dream',[2,3,4],['mul',2,['exp',['div',3,4]]]),('S',[2,3,4],['div',3,['ln',['div',4,2]]])]:
 assert json.loads(subprocess.check_output(['sh',str(p),mode],input=json.dumps(z).encode()))==out
for mode,z in [('compose',[1,0,1,3]),('solution',[-1,2]),('dream',[0,3,4]),('dream',[2,3,0]),('S',[2,0,4]),('S',[2,3,2])]:
 assert subprocess.run(['sh',str(p),mode],input=json.dumps(z).encode(),capture_output=True).returncode!=0
print('PASS: 256 products, 256 sums, 259 codecs, 4 CLI, 6 invalid; quine and size',hashlib.sha256(raw).hexdigest())
