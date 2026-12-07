import itertools,json,hashlib
from modules import evaluate,frontier

def step(x):
    x=tuple(x); evaluate(x)
    if sum(x)!=6: raise ValueError('budget')
    def rank(y):
        m=evaluate(y)
        return (m['WORLD'],m['PEACE'],m['LIFE']+m['EDU'],y)
    neighbors=[y for y in itertools.product(range(5),repeat=3) if sum(y)==6 and sum(abs(a-b) for a,b in zip(x,y))<=2]
    return max(neighbors,key=rank)

def advance(x,n):
    if type(n)!=int or not 0<=n<=100: raise ValueError('steps')
    for _ in range(n): x=step(x)
    return tuple(x)

def checkpoint(x):
    x=tuple(x)
    step(x)
    payload=json.dumps({'version':1,'state':x},sort_keys=True,separators=(',',':'))
    return json.dumps({'payload':payload,'sha256':hashlib.sha256(payload.encode()).hexdigest()},sort_keys=True)

def restore(raw):
    if len(raw)>1024: raise ValueError('size')
    d=json.loads(raw); p=d['payload']
    if hashlib.sha256(p.encode()).hexdigest()!=d['sha256']: raise ValueError('digest')
    v=json.loads(p)
    if v['version']!=1: raise ValueError('version')
    x=tuple(v['state']); step(x)
    return x
