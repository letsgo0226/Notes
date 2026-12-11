from itertools import product
# Signed two's-complement addition/subtraction, LSB first, fixed-width.
# Multiplication uses a tape-controlled shift/add loop; width is host framing.
R={(op,c,a,b):( (a+(b^op)+c)&1,(a+(b^op)+c)>>1) for op,c,a,b in product(range(2),repeat=4)}
def add(a,b,op=0):
 c=op;out=[]
 for x,y in zip(a,b):
  z,c=R[op,c,x,y];out.append(z)
 return out

def mul(a,b):
 out=[0]*len(a)
 for bit in b:
  if bit:out=add(out,a)
  a=[0]+a[:-1]
 return out

def run(op,a,b):
 w=2*max(a.bit_length(),b.bit_length())+3
 def tape(x):return [(x>>i)&1 for i in range(w)]
 x,y=tape(a),tape(b)
 z=mul(x,y) if op=='mul' else add(x,y,int(op=='sub'))
 n=sum(v<<i for i,v in enumerate(z));return n-(1<<w) if z[-1] else n
if __name__=='__main__':
 for a,b in product(range(-32,32),repeat=2):
  for op,v in [('add',a+b),('sub',a-b),('mul',a*b)]:assert run(op,a,b)==v
 print('12288 signed cases PASS; 16 carry rows; host scan and multiplication loop remain')
