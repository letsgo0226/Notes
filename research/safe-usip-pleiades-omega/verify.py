import itertools,subprocess,pathlib,json,hashlib
p=pathlib.Path(__file__).with_name('core.sh'); b=p.read_bytes()
assert len(b)<=2048 and subprocess.check_output(['sh',str(p)])==b
xs=list(itertools.product((0,1),repeat=12)); bad=[None,[],[True]*12,[2]*12,{},'bad']
raw=''.join(json.dumps(x)+'\n' for x in xs+bad)+'{\n'
y=list(map(int,subprocess.check_output(['sh',str(p),'check'],input=raw.encode()).split()))
assert len(y)==len(xs)+len(bad)+1
expected=[int(set(i for i,v in enumerate(x) if v)==set([0,1,2,3,4,5,10,11])|set(i for i in (7,8,9) if x[i]) and sum(x[7:10])>=2) for x in xs]
assert y==expected+[0]*(len(bad)+1)
print(len(b),hashlib.sha256(b).hexdigest(),len(xs),sum(expected),len(bad)+1)
