# Two-tape codec. LSB-first number, byte input/output on second tape.
# Blank=-1, left boundary=-2. Output bytes of decode are reversed.
R={}
def put(q,a,b,n,x,y,d,e):R[q,(a,b)]=n,(x,y),(d,e)
for b in range(-1,256):
 for a in (0,1):
  put('next',a,b,'halt' if b==-1 else ('m',b+1),a,b,0,0)
 for c in range(257):
  for a in (0,1,-1):
   v=257*max(a,0)+c
   if a==-1 and c==0:put(('m',c),a,b,'back',a,b,-1,1)
   else:put(('m',c),a,b,('m',v//2),v%2,b,1,0)
 for a in (0,1):put('back',a,b,'back',a,b,-1,0)
 put('back',-2,b,'next',-2,b,1,0)
# Decode scans to MSB, divides right-to-left, erases leading quotient zeros.
for a in (0,1):put('seek',a,-1,'seek',a,-1,1,0)
put('seek',-1,-1,'top',-1,-1,-1,0)
put('top',1,-1,'check',1,-1,-1,0)
put('top',0,-1,'bad',0,-1,0,0)
put('check',-2,-1,'halt',-2,-1,0,0)
for a in (0,1):put('check',a,-1,('d',1,0),a,-1,0,0)
# top bit 1 was consumed, erase it before division of remaining bits
# check needs to revisit top to erase it.
for a in (0,1):put('check',a,-1,'erase',a,-1,1,0)
put('erase',1,-1,('d',1,0),-1,-1,-1,0)
for r in range(257):
 for started in (0,1):
  for a in (0,1):
   v=2*r+a;y=v//257;z=started or y
   put(('d',r,started),a,-1,('d',v%257,z),y if z else -1,-1,-1,0)
  put(('d',r,started),-2,-1,'seek' if r and started else 'bad',-2,r-1 if r and started else -1,1,1 if r and started else 0)
def run(q,t):
 h=[0,0]
 while q not in ('halt','bad'):
  q,w,d=R[q,tuple(z.get(i,-1) for z,i in zip(t,h))]
  for z,i,v in zip(t,h,w):z[i]=v
  h=[i+j for i,j in zip(h,d)]
 if q=='bad':raise ValueError('invalid code')
 return t
def encode(b):
 t=run('next',[{-1:-2,0:1},dict(enumerate(b))])[0]
 return sum(v<<i for i,v in t.items() if i>=0 and v>=0)
def decode(n):
 if n<1:raise ValueError('invalid code')
 t=run('seek',[{-1:-2,**dict(enumerate(map(int,bin(n)[:1:-1])))},{}])[1]
 return bytes(t[i] for i in sorted(t,reverse=True) if t[i]>=0)
if __name__=='__main__':
 import random
 rng=random.Random(257)
 cases=[b'',bytes(range(256))]+[bytes([i]) for i in range(256)]+[rng.randbytes(rng.randrange(17)) for _ in range(64)]
 for b in cases:
  n=1
  for x in b:n=257*n+x+1
  assert encode(b)==n and decode(n)==b
 for n in (0,-1,2,256,257,514):
  try:decode(n)
  except ValueError:pass
  else:raise AssertionError(n)
 print(len(cases),'roundtrips; 6 invalid; rows',len(R))
