import itertools,json,subprocess,pathlib,hashlib
p=pathlib.Path(__file__).with_name('tt.sh');b=p.read_bytes();assert len(b)<=2048 and subprocess.check_output(['sh',str(p)])==b
atoms=['a','b'];fs=atoms+[['!',a] for a in atoms]+[[op,a,c] for op in ['&','|'] for a in atoms for c in atoms]
def ev(f,w):
 if isinstance(f,str):return w.get(f,False)
 if f[0]=='!':return not ev(f[1],w)
 return (ev(f[1],w) and ev(f[2],w)) if f[0]=='&' else (ev(f[1],w) or ev(f[2],w))
worlds=[dict(zip(atoms,v)) for v in itertools.product([False,True],repeat=2)]
cases=[([a,b],c) for a,b,c in itertools.product(fs,repeat=3)]
out=subprocess.check_output(['sh',str(p),'check'],input=''.join(json.dumps(x)+'\n' for x in cases).encode()).splitlines()
assert len(out)==len(cases)
for (ps,c),line in zip(cases,out):
 s,w=json.loads(line);m=[v for v in worlds if all(ev(f,v) for f in ps)];bad=[v for v in m if not ev(c,v)]
 assert s==('inconsistent' if not m else 'counterexample' if bad else 'valid')
 if bad:assert all(ev(f,w) for f in ps) and not ev(c,w)
print(len(b),hashlib.sha256(b).hexdigest(),len(cases),'PASS')
