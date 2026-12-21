import itertools, math, wave, struct, hashlib, json
STATES=tuple(x for x in itertools.product(range(5),repeat=3) if sum(x)==6)
MODULES=('CL','MUSIC','LIFE','PEACE','EDU','UFO','GAI','WORLD')
def metrics(x):
 h,s,e=x; return (min(x),s,h,min(h,s),e,6-sum(x),min(s,e),min(x))
def operator(weights):
 if len(weights)!=8 or any(type(w)!=int or abs(w)>10 for w in weights): raise ValueError('weights')
 return tuple(max((y for y in STATES if sum(abs(a-b) for a,b in zip(x,y))<=2),key=lambda y:(sum(a*b for a,b in zip(weights,metrics(y))),-sum(k*k for k in y),y)) for x in STATES)
def higher(table):
 if len(table)!=len(STATES) or any(y not in STATES for y in table): raise ValueError('table')
 return tuple(table[STATES.index(y)] for y in table)
def trajectory(table,x):
 seen=[]
 while x not in seen:
  seen.append(x); x=table[STATES.index(x)]
 return seen,seen[seen.index(x):]
def snapshot(table):
 higher(table); p=json.dumps({'version':1,'table':table},sort_keys=True,separators=(',',':')); return json.dumps({'payload':p,'sha256':hashlib.sha256(p.encode()).hexdigest()},sort_keys=True)
def restore(raw):
 if len(raw)>4096: raise ValueError('size')
 d=json.loads(raw); p=d['payload']; v=json.loads(p)
 if hashlib.sha256(p.encode()).hexdigest()!=d['sha256'] or v['version']!=1: raise ValueError('integrity')
 t=tuple(map(tuple,v['table'])); higher(t); return t
def audio(path,states):
 if not 1<=len(states)<=19 or any(x not in STATES for x in states): raise ValueError('states')
 rate=16000; frames=bytearray()
 for x in states:
  for k in metrics(x):
   f=261.625565*2**((0,2,4,7,9)[min(k,4)]/12); n=rate//4
   for i in range(n):
    env=min(1,i/160,(n-1-i)/160); frames.extend(struct.pack('<h',round(5000*env*math.sin(2*math.pi*f*i/rate))))
 with wave.open(str(path),'wb') as w: w.setparams((1,2,rate,0,'NONE','not compressed')); w.writeframes(frames)
