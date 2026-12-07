import pathlib, subprocess, json, itertools, hashlib
root=pathlib.Path(__file__).resolve().parent
p=root/'core.sh'
def run(*a,data=b''):
    return subprocess.check_output(['sh',str(p),*a],input=data,timeout=10)
raw=p.read_bytes()
assert len(raw)<=2048
assert run()==raw
assert run('decode',data=run('self'))==raw
for b in (b'',bytes(range(256)),b'hello'):
    assert run('decode',data=run('encode',data=b))==b
notes=json.loads(run('music','12'))
assert len(notes)==12 and notes[0]==440
assert all(abs(y/x-2**(1/12))<1e-12 for x,y in zip(notes,notes[1:]))
v=[x for x in itertools.product(range(5),repeat=3) if sum(x)<=6]
def obj(x):return (2*x[0]+x[1],2*x[2]+x[1],-sum(x))
expected=set()
for x in v:
    a=obj(x)
    if not any(all(b[i]>=a[i] for i in range(3)) and any(b[i]>a[i] for i in range(3)) for b in map(obj,v)):
        expected.add(x)
assert set(map(tuple,json.loads(run('world'))))==expected
from music import scores,render
assert len(list(scores(range(3),4)))==81
assert render([0,1],[440,880])==[440,880]
print(json.dumps({'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'pareto_count':len(expected),'status':'pass'}))
