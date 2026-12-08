import itertools,json,subprocess,pathlib
p=pathlib.Path(__file__).with_name("core.sh")
def call(*a):return subprocess.check_output(["sh",str(p),*map(str,a)],timeout=30)
assert len(p.read_bytes())<=2048
assert call()==p.read_bytes()
count=0
for n in range(2,5):
 for b in range(7):
  d=json.loads(call(n,b))
  assert call(n,b)==call(n,b)
  states=list(itertools.product(range(b+1),repeat=n))
  states=[list(x) for x in states if sum(x)==b]
  assert d["states"]==states
  assert all(len(x)==n and sum(x)==b and min(x)>=0 for x in d["transitions"])
  v=[[sum(min(a,1+(k+i)%3) for i,a in enumerate(x)) if k%2 else -sum((a-(k+i)%3)**2 for i,a in enumerate(x)) for k in range(17)] for x in states]
  assert v==d["scores"]
  expected=[i for i,a in enumerate(v) if not any(min(y-x for x,y in zip(a,c))>=0 and sum(c)>sum(a) for c in v)]
  assert expected==d["pareto"]
  def transition(x,r):
   y=x[:]
   for i in range(n):
    j=(i+1)%n
    if y[i]-y[j]>r:y[i]-=1;y[j]+=1
   return y
  r=min((sum(sum(a*a for a in transition(x,q)) for x in states),q) for q in (1,2,3))[1]
  assert r==d["rule"] and d["meta_fixed"]
  assert d["transitions"]==[transition(x,r) for x in states]
  count+=1
assert subprocess.run(["sh",str(p),"6","9"],capture_output=True).returncode!=0
print("verified",count,"finite cases")
