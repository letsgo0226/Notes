# Fixed three-tape unary magnitude addition; blank=0, mark=1.
# State 0 copies A; state 1 copies B; state 2 halts.
from itertools import product
R={(q,a,b,c):(q if (a,b)[q] else q+1,(a,b,1 if (a,b)[q] else c),(1,0,1) if q==0 and a else (0,1,1) if q==1 and b else (0,0,0)) for q,a,b,c in product(range(2),range(2),range(2),range(2))}
def run(a,b):
 t=[set(range(a)),set(range(b)),set()];h=[0,0,0];q=0
 while q!=2:
  q,w,d=R[q,*(int(i in z) for i,z in zip(h,t))]
  for z,i,v in zip(t,h,w):
   (z.add if v else z.discard)(i)
  h=[i+j for i,j in zip(h,d)]
 return len(t[2])
if __name__=='__main__':
 for a,b in product(range(64),repeat=2):assert run(a,b)==a+b
 print('4096 cases PASS; 16 fixed rows')
