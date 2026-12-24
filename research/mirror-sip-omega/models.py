from itertools import product

def causal(edges):
 return all(0<=a<b<4 for a,b in edges)
def proximity(x,y,v,w):
 return min(abs(x+v*t-y-w*t) for t in range(4))
def energy(b,c):
 return b-c if 0<c<=b else None
def advance(t,end):
 return t+1 if 0<=t<end else None

def verify():
 assert causal([(0,1),(1,3)]) and not causal([(0,1),(1,0)])
 n=0
 for x,y,v,w in product(range(-2,3),repeat=4):
  d=proximity(x,y,v,w)
  assert d>=0 and d==proximity(y,x,w,v)
  n+=1
 assert proximity(0,2,1,-1)==0
 for b,c in product(range(5),repeat=2):
  z=energy(b,c)
  assert (z is None)==(c==0 or c>b)
  if z is not None:assert 0<=z<b
 for t,end in product(range(5),repeat=2):
  z=advance(t,end)
  assert (z is None)==(t>=end)
  if z is not None:assert t<z<=end
 print('PASS',n,25,25,'synthetic cases; causal examples 2')
if __name__=='__main__':verify()
