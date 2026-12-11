from itertools import product
# Three tapes A,B,Q; LSB first, L/R boundaries, blank _. Fixed-width two's complement.
# All arithmetic control is in R. Host only frames, steps and decodes.
R={}
def row(q,s,n,w,d):
 assert (q,s) not in R
 R[q,s]=n,w,d
for a,b,c in product('01LR_',repeat=3):
 s=(a,b,c)
 for op in (0,1):
  for carry in (0,1):
   q=('add',op,carry)
   if a in '01' and b in '01' and c in '01':
    v=int(a)+(int(b)^op)+carry
    row(q,s,('add',op,v//2),(a,b,str(v%2)),(1,1,1))
   elif s==('R','R','R'):row(q,s,'halt',s,(0,0,0))
 # Multiplication: B head stays on current multiplier bit during addition.
 if a in '01' and b in '01' and c in '01':
  row('loop',s,'sum0' if b=='1' else 'shift0',s,(0,0,0))
 if b=='R':row('loop',s,'halt',s,(0,0,0))
 for k in (0,1):
  if a in '01' and c in '01':
   v=int(a)+int(c)+k
   row('sum'+str(k),s,'sum'+str(v//2),(a,b,str(v%2)),(1,0,1))
  elif a==c=='R':row('sum'+str(k),s,'rewind',s,(-1,0,-1))
  if a in '01':row('shift'+str(k),s,'shift'+a,(str(k),b,c),(1,0,0))
  elif a=='R':row('shift'+str(k),s,'backA',s,(-1,0,0))
 if a in '01' and c in '01':row('rewind',s,'rewind',s,(-1,0,-1))
 elif a==c=='L':row('rewind',s,'shift0',s,(1,0,1))
 if a in '01':row('backA',s,'backA',s,(-1,0,0))
 elif a=='L':row('backA',s,'loop',s,(1,1,0))
def run(op,a,b):
 w=2*max(a.bit_length(),b.bit_length())+3
 def tape(x):return dict(enumerate('L'+''.join(str((x>>i)&1) for i in range(w))+'R',-1))
 t=[tape(a),tape(b),tape(0)];h=[0]*3
 q={'add':('add',0,0),'sub':('add',1,1),'mul':'loop'}[op]
 for _ in range(10*(w+2)**2):
  if q=='halt':break
  q,v,d=R[q,tuple(z.get(i,'_') for z,i in zip(t,h))]
  for z,i,x in zip(t,h,v):z[i]=x
  h=[i+j for i,j in zip(h,d)]
 else:raise RuntimeError('fuel')
 n=sum(int(t[2][i])<<i for i in range(w))
 return n-(1<<w) if t[2][w-1]=='1' else n
if __name__=='__main__':
 for a,b in product(range(-16,16),repeat=2):
  for op,v in [('add',a+b),('sub',a-b),('mul',a*b)]:assert run(op,a,b)==v
 print('3072 signed cases PASS;',len(R),'fixed rows')
