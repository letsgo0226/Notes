import itertools,json,pathlib,subprocess,hashlib
p=pathlib.Path(__file__).with_name('core.sh');b=p.read_bytes()
assert len(b)<=2048 and subprocess.check_output(['sh',str(p)])==b
xs=list(itertools.product(range(3),repeat=9))
raw=''.join(json.dumps(x)+'\n' for x in xs)+'null\n{}\n{\n'
y=list(map(int,subprocess.check_output(['sh',str(p),'check'],input=raw.encode()).split()))
expected=[int(t-r>=e and d==2 and c in range(1,b+1) and h!=0 and (a,k)==(1,1)) for r,e,t,d,b,c,h,a,k in xs]
assert y==expected+[0]*3
# Tightening threshold cannot admit a previously rejected state.
lookup=dict(zip(xs,expected))
for x,v in lookup.items():
 if x[2]>0:assert lookup[x[:2]+(x[2]-1,)+x[3:]]<=v
print(len(b),hashlib.sha256(b).hexdigest(),len(xs),sum(expected),'PASS')
