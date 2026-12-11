import pathlib,shlex,ast,sys,io,contextlib,json,itertools,math,hashlib,subprocess
p=pathlib.Path(__file__).with_name('SR_SAFE_Omega.sh'); b=p.read_bytes(); assert len(b)<=2048 and b.isascii() and b.count(b'\n')==1
code=shlex.split(b.decode())[4]; s=ast.literal_eval(ast.parse(code).body[0].value); ns={'s':s}; old=sys.argv
with contextlib.redirect_stdout(io.StringIO()):
 sys.argv=['core'];exec(s,ns)
sys.argv=old
assert subprocess.check_output(['sh',str(p)])==b
def call(k,v):
 o=io.StringIO()
 with contextlib.redirect_stdout(o):ns['main']([k,json.dumps(v)])
 return json.loads(o.getvalue())
c=[0,0,0,0]
for n in range(1,5):
 for f in itertools.product(range(n),repeat=n):
  for x in range(n):assert call('step',[list(f),x])==f[x];c[0]+=1
fs=[[0,0],[0,1],[1,0],[1,1]]
for h in itertools.product(range(4),repeat=4):
 for i in range(4):assert call('lift',[fs,list(h),i])==fs[h[i]];c[1]+=1
for n,x,t,g in itertools.product(range(1,6),(0,1,4),(0,.01,.5),(0,.2,2)):
 z=call('mode',[n,x,t,g]);assert math.isclose(math.hypot(*z),math.exp(-x-g*t),abs_tol=1e-12);c[2]+=1
for k,v in [('step',[[1],0]),('step',[[0],True]),('lift',[[[0],[1]],[0,1],0]),('mode',[0,0,0,0]),('mode',[1,0,100,100]),('mode',[1,float('nan'),0,0]),('hardware',[])]:
 try:call(k,v)
 except ValueError:c[3]+=1
 else:raise AssertionError((k,v))
assert subprocess.run(['sh',str(p),'hardware','[]'],capture_output=True).returncode!=0
print(c,len(b),hashlib.sha256(b).hexdigest())
