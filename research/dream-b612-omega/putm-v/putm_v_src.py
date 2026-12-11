import sys,json
J=lambda x:json.dumps(x,separators=(',',':')).encode()
G=lambda b:int.from_bytes(b'\1'+b,'big')
def D(n):
 b=n.to_bytes((n.bit_length()+7)//8,'big')
 if b[:1]!=b'\1':raise ValueError()
 return b[1:]
def T(n,R,I,f):
 M={}
 for q,*r in R:
  k=q,tuple(r[:n])
  if len(r)!=1+3*n or k in M or min(q,r[n])<0 or min(r)<-1 or max(r[-n:])>1:raise ValueError()
  M[k]=r[n:]
 if len(I)!=n or n<1 or f<0 or any(v<0 for a in I for v in a):raise ValueError()
 B=[dict(enumerate(a)) for a in I];h=[0]*n;q=0
 for t in range(f+1):
  r=M.get((q,tuple(b.get(i,-1) for b,i in zip(B,h))))
  if r is None or t==f:return [int(r is not None),t,q,h,[sorted(b.items()) for b in B]]
  q=r[0]
  for j,b in enumerate(B):
   i=h[j];v=r[j+1];h[j]+=r[n+1+j]
   if v<0:b.pop(i,None)
   else:b[i]=v
def Q():
 z=-1
 R=[[0,z,z,1,z,z,-1,0],[1,z,z,2,z,z,1,0],[2,z,z,3,z,35,-1,1],[3,z,z,4,z,z,1,0],[4,z,z,5,z,z,0,0]]
 for c in b'0123456789abcdef':
  for q,d in ((1,-1),(2,1),(3,-1),(4,1)):
   R.append([q,c,z,q,c,c if d==1 else z,d,int(d==1)])
 x=J(sorted(R)).hex().encode();n=len(x)
 R=[[i,z,z,i+1,c,z,1,0] for i,c in enumerate(x)]+[[q+n,a,b,s+n,c,d,i,j] for q,a,b,s,c,d,i,j in R]
 return bytes(v for i,v in T(2,R,[[],[]],6*n)[4][1])
P=lambda a:G(J(a))
N=lambda x:[0,hex(x)]
S=lambda p,a:P([3,N(p),N(a),[1]])
def F(f):
 d=P([3,[3,N(f),[2,[1],[1]],[0,'0']],[4],[0,'0']])
 return S(d,d)
def V(p,x,y,n):
 def E(r,x,y):
  nonlocal n
  if n<=0:raise TimeoutError()
  n-=1
  o,*a=r
  if o==0:return int(a[0],16)
  if o in (1,4):return (x,y)[o==4]
  v=lambda a:E(a,x,y)
  if o==2:return S(v(a[0]),v(a[1]))
  if o==3:return E(json.loads(D(v(a[0]))),v(a[1]),v(a[2]))
  if o==5:
   k,R=a
   I=[list(bin(z)[2:].encode()) for z in (x,y)][:k]+[[]]*max(k-2,0)
   s,t,q,h,B=T(k,R,I,n)
   n-=t
   if s:raise TimeoutError()
   return int(bytes(v for i,v in B[-1]),2)
  raise ValueError()
 if min(p,x,y,n)<0:raise ValueError()
 try:return [0,hex(E(json.loads(D(p)),x,y))]
 except (TimeoutError,RecursionError):return [1]
def A(a,b,d=0):
 w=max(len(a),len(b))+1-d;x,y=(list(map(int,s.zfill(w)[::-1])) for s in (a,b))
 R=[]
 for m in range(8):
  c,i,j=m>>2,m>>1&1,m&1;z=i+(1-2*d)*(j+c)
  R.append([c,i,j,-1,int(z<0 or z>1),i,j,z%2,1,1,1])
 s,t,c,h,B=T(3,R,[x,y,[]],w)
 return c,(''.join(str(v) for i,v in B[-1][::-1]).lstrip('0') or '0')
def C(o,a,b):
 def fmt(s,n=0):
  s=s.lstrip('0') or '0'
  return ('-' if n and s!='0' else '')+s
 def split(s):
  v=s.removeprefix('-')
  if not v or set(v)-set('01'):raise ValueError()
  return s!=v,fmt(v)
 x,a=split(a);y,b=split(b);q='0'
 if o=='sub':o='add';y=not y
 if o=='add':
  c,q=A(a,b,x!=y)
  if x!=y and c:x=y;c,q=A(b,a,1)
 elif o=='mul':
  x=x!=y
  for c in b:
   q=q+'0'
   if c=='1':q=A(q,a)[1]
 elif o in ('div','mod'):
  if b=='0':return []
  r='0';q=''
  for c in a:
   r+=c
   u,v=A(r,b,1)
   q+=str(1-u)
   if not u:r=v
  return [fmt(q,x!=y),fmt(r,x)] if o=='div' else [fmt(r,x)]
 else:raise ValueError()
 return [fmt(q,x)]
a=sys.argv[1:];w=sys.stdout.buffer.write
if not a:w(B)
else:
 c,*a=a;I=sys.stdin.buffer
 if c in ('encode','pack'):print(hex(G(I.read()) if c=='encode' else P(json.load(I))))
 elif c=='decode':w(D(int(a[0],16)))
 elif c=='tmquine':w(Q())
 elif c=='tm':print(J(T(*json.load(I))).decode())
 elif c=='calc':print(J(C(*a)).decode())
 else:
  a=list(map(lambda x:int(x,16),a))
  print(J(V(*a)).decode() if c=='run' else hex({'bind':S,'fixed':F}[c](*a)))
