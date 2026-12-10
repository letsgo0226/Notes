import sys,json
A=(2,2,1,2,1,1,3,4)
def G(x):return int.from_bytes(b'\1'+x,'big')
def D(n):
 b=n.to_bytes((n.bit_length()+7)//8,'big')
 if b[:1]!=b'\1':raise ValueError()
 return b[1:]
def P(p):
 b=bytearray()
 if not p:raise ValueError()
 for o,*a in p:
  if len(a)!=A[o] or any(type(x)!=int or x<0 for x in [o]+a) or o in (3,4) and a[-1]>=len(p):raise ValueError()
  for x in [o]+a:
   while x>=128:b.append(x%128+128);x>>=7
   b.append(x)
 return G(b)
def U(n):
 p=[];a=[];x=s=0
 for b in D(n):
  x|=(b%128)<<s;s+=7
  if b<128:
   a.append(x);x=s=0
   if len(a)==A[a[0]]+1:p.append(a);a=[]
 if P(p)!=n:raise ValueError()
 return p
def S(p,a):return P([[1,1,0],[0,0,a],[0,2,p],[7,3,2,0,1],[5,3]])
def F(f):
 d=P([[6,2,0,0],[0,3,f],[0,4,0],[7,5,3,2,4],[7,6,5,1,4],[5,6]])
 return S(d,d)
def V(p,a=0,b=0,f=256):
 if min(p,a,b,f)<0:raise ValueError()
 z=[];r={0:a,1:b};i=0
 for t in range(f):
  try:
   if type(p)==int:p=U(p)
   o,*v=p[i]
  except (ValueError,IndexError):return ['invalid',None,t]
  i+=1;g=lambda k:r.get(k,0);d=v[0]
  if o==0:r[d]=v[1]
  if o==1:r[d]=g(v[1])
  if o==2:r[d]=g(d)+1
  if o==3:
   if g(d):r[d]-=1
   else:i=v[1]
  if o==4:i=d
  if o==5:
   y=g(d)
   if not z:return ['halted',hex(y),t+1]
   p,i,r,d=z.pop();r[d]=y
  if o==6:r[d]=S(g(v[1]),g(v[2]))
  if o==7:z.append((p,i,r,d));p,i,r=g(v[1]),0,{0:g(v[2]),1:g(v[3])}
 return ['limit',None,f]
def T(n,L,I,f):
 R={}
 for a in L:
  q,*r=a
  k=q,tuple(r[:n])
  if len(a)!=2+3*n or k in R or min(q,r[n])<0 or min(r)<-1 or max(r[-n:])>1:raise ValueError()
  R[k]=r[n:]
 if len(I)!=n or min(n,f+1)<1 or any(x<0 for a in I for x in a):raise ValueError()
 B=[dict(enumerate(x)) for x in I];h=[0]*n;q=0
 for t in range(f+1):
  r=R.get((q,tuple(b.get(i,-1) for b,i in zip(B,h))))
  if r is None or t==f:return ['halted' if r is None else 'limit',t,q,h,[sorted(b.items()) for b in B]]
  q=r[0]
  for j,b in enumerate(B):
   i=h[j];v=r[1+j];h[j]+=r[n+1+j]
   if v<0:b.pop(i,None)
   else:b[i]=v
def K():
 z=-1
 r=[[0,z,z,1,z,z,-1,0],[1,z,z,2,z,z,1,0],[2,z,z,3,z,35,-1,1],[3,z,z,4,z,z,1,0],[4,z,z,5,z,z,0,0]]
 for h in b'0123456789abcdef':
  for i,j,k in ((1,-1,0),(2,1,1),(3,-1,0),(4,1,1)):r.append([i,h,z,i,h,h if k else z,j,k])
 x=json.dumps(sorted(r),separators=(',',':')).encode().hex().encode();n=len(x)
 r=[[i,z,z,i+1,h,z,1,0] for i,h in enumerate(x)]+[[a+n,b,c,d+n,e,f,g,h] for a,b,c,d,e,f,g,h in r]
 y=T(2,r,[[],[]],16*n)
 if y[0]!='halted':raise ValueError()
 return bytes(v for i,v in y[4][1])
a=sys.argv[1:]
if not a:sys.stdout.write(SOURCE_QUINE)
else:
 c,*a=a
 if c=='encode':print(hex(G(sys.stdin.buffer.read())))
 elif c=='decode':sys.stdout.buffer.write(D(int(a[0],16)))
 elif c=='pack':print(hex(P(json.load(sys.stdin))))
 elif c=='tmquine':sys.stdout.buffer.write(K())
 elif c=='tm':print(json.dumps(T(*json.load(sys.stdin)),separators=(',',':')))
 else:
  a=[int(x,16) for x in a]
  print(json.dumps(V(*a),separators=(',',':')) if c=='run' else hex({'bind':S,'fixed':F}[c](*a)))
