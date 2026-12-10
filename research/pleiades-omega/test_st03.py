import itertools,json
from modules import evaluate,frontier,MODULES
from evolution import step,advance,checkpoint,restore
from score import events,page
v=[x for x in itertools.product(range(5),repeat=3) if sum(x)<=6]
for h,s,e in v:
    assert tuple(evaluate((h,s,e)).values())==(min(h,s,e),s,h,min(h,s),e,6-h-s-e,min(s,e),min(h,s,e))
    assert tuple(evaluate((h,s,e)))==MODULES
w=[x for x in v if sum(x)==6]
f=lambda x:(x[0]+x[2],min(x[:2]),min(x))
assert set(frontier())=={x for x in w if not any(f(y)!=f(x) and all(a>=b for a,b in zip(f(y),f(x))) for y in w)}
for x in w:
    y=advance(x,100); assert step(y)==y
    assert advance(restore(checkpoint(advance(x,2))),3)==advance(x,5)
    assert y in w
for bad in ((-1,2,5),(1,1,1)):
    try: step(bad)
    except ValueError: pass
    else: raise AssertionError('invalid state')
d=json.loads(checkpoint(w[0]));d['sha256']='0'*64
try: restore(json.dumps(d))
except ValueError: pass
else: raise AssertionError('corruption')
a=events(19,440,(0,3,7),(1,3));assert len(a)==6
assert list(page(a,2,0,18))+list(page(a,2,18,18))==list(itertools.product(a,repeat=2))
print(json.dumps({'status':'pass','allocations':len(v),'equal_budget':len(w),'frontier':frontier(),'fixed_points':sorted({advance(x,100) for x in w})}))
