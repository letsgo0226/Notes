from itertools import product
# MSB-first binary division by 257: remainder is finite control.
DIV={(r,b):((2*r+b)//257,(2*r+b)%257) for r,b in product(range(257),range(2))}
# LSB-first multiplication by 257 plus digit: carry is finite control.
MUL={(c,b):((257*b+c)%2,(257*b+c)//2) for c,b in product(range(257),range(2))}
def step(table,state,tape):
 out=[]
 for bit in tape:
  digit,state=table[state,bit];out.append(digit)
 return out,state
def encode(data):
 bits=[1]
 for b in data:
  bits,c=step(MUL,b+1,bits)
  while c:bits.append(c%2);c//=2
 return sum(b<<i for i,b in enumerate(bits))
def decode(n):
 if n<1:raise ValueError('sentinel')
 out=[]
 while n!=1:
  bits,r=step(DIV,0,map(int,bin(n)[2:]))
  if not r:raise ValueError('zero digit')
  out.append(r-1);n=0
  for b in bits:n=2*n+b
  if not n:raise ValueError('sentinel')
 return bytes(reversed(out))
if __name__=='__main__':
 import random
 rng=random.Random(257)
 cases=[b'',bytes(range(256))]+[bytes([i]) for i in range(256)]+[rng.randbytes(rng.randrange(65)) for _ in range(256)]
 for b in cases:
  n=1
  for x in b:n=257*n+x+1
  assert encode(b)==n and decode(n)==b
 for n in (0,-1,2,256,257,514):
  try:decode(n)
  except ValueError:pass
  else:raise AssertionError(n)
 print(len(cases),'roundtrips; 6 invalid codes; PASS')
