import sys,json
J=lambda x:json.dumps(x,separators=(',',':')).encode()
def T(n,R,I,f):
 M={tuple(r[:n+1]):r[n+1:] for r in R}
 if n<1 or len(I)!=n or f<0 or len(M)!=len(R) or any(len(r)!=2+3*n or min(r)<-1 or min(r[0],r[n+1])<0 or max(r[-n:])>1 for r in R) or any(v<0 for a in I for v in a):raise ValueError()
 B=[dict(enumerate(a)) for a in I];h=[0]*n;q=0
 for t in range(f+1):
  r=M.get((q,*(b.get(i,-1) for b,i in zip(B,h))))
  if r is None or t==f:return [int(r is not None),t,q,h,[sorted(b.items()) for b in B]]
  q=r[0]
  for j,b in enumerate(B):
   i=h[j];v=r[j+1];h[j]+=r[n+1+j]
   if v<0:b.pop(i,None)
   else:b[i]=v
def Q():
 x=b'fdff23fdff';n=len(x)+2
 R=[[i,-1,-1,i+1,v,-1,int(i<n-1),0] for i,v in enumerate((*x,256,256))]
 for i,k in enumerate(bytes.fromhex(x.decode()),n):
  for c in (-1,256,*X):
   if k==253:R.append([i,c,-1,i+(c<0),c,-1,1 if c<0 else -1,0])
   elif k<253:R.append([i,c,-1,i+1,c,k,0,1])
   elif c>=0:R.append([i,c,-1,i+(c==256),c,c if c<256 else -1,1,int(c<256)])
 return bytes(v for i,v in T(2,R,[[],[]],6*n)[4][1])
G=lambda b:b'1'+b.hex().encode()
def D(p):
 if p[:1]!=b'1':raise ValueError()
 return bytes.fromhex(p[1:].decode())
S=lambda p,a:G(p+b'.'+a+b'.x.u')
def F(f):
 d=G(f+b'.x.x.s.0.u.y.0.u')
 return S(d,d)
def V(p,x,y,n):
 def E(p,x,y):
  nonlocal n
  p=D(p)
  if p[:1]==b't':
   k,R=json.loads(p[1:]);I=[list(bin(int(z,16))[2:].encode()) for z in (x,y)][:k]+[[]]*max(k-2,0)
   f,t,_,_,Y=T(k,R,I,n);n-=t
   if f:raise TimeoutError()
   return format(int(bytes(v for _,v in Y[-1]),2),'x').encode()
  s=[]
  for c in p.split(b'.'):
   if n<=0:raise TimeoutError()
   n-=1
   if c==b'x':s.append(x)
   elif c==b'y':s.append(y)
   elif c==b's':a=s.pop();s.append(S(s.pop(),a))
   elif c==b'u':b=s.pop();a=s.pop();s.append(E(s.pop(),a,b))
   else:
    if not c or set(c)-X:raise ValueError()
    s.append(c)
  z,=s
  return z
 try:return [0,'0x'+E(p,x,y).decode()]
 except (TimeoutError,RecursionError):return [1]
X=set(b'0123456789abcdef')
def M(o):
 R=[];add=o<2
 for z in range(4):
  l=16+z;v=64*z+1;a=z>>1;b=(z&1)^(o==1)
  p=(('+012cc' if a==b else '-012c1 -102dd') if add else 'z010c1 j01032 +20233 l00044 r01000' if o==2 else 'z010e1 o03022 -01435 l01144 l03322 r03066 z030c7 r01088 l02299 -014a5 -010bb o02055').split()
  g=a if add else a^b
  R.append([0,l,v,l,1])
  for i in range(15):
   k,*r=p[i] if i<len(p) else 'h00000'
   x,y,w,j,h=map(lambda c:int(c,16),r);ns=(j,h)
   def E(i):return v+4*i+3*(p[i][0]=='r')
   q=v+4*i
   for f in range(4):
    for c in (*range(16),l,20):
     n=q+f;t=c;d=1
     if f==2:
      d=-1
      if c==20:continue
      if c==l:
       if k=='h':n=1004 if i==14 else 1000+2*(g^(i==13))+a;d=0
       else:n=E(i);d=1
     elif k=='h':continue
     elif f==3:
      if k!='r' or c==l:continue
      if c==20:n=q;d=-1
     elif c==l:
      if k!='r':continue
      n=E(j)
     elif c==20:
      if k=='r':continue
      n=v+4*ns[f]+2;d=-1
     else:
      z0=c>>y&1
      if k in '+-':
       s=(c>>x&1)+(1-2*(k=='-'))*(z0+f)
       n=q+(s<0 or s>1);t=c^((c>>w&1)^(s&1))<<w if w<4 else c
      if k in 'lr':n=q+z0;t=c^(z0^f)<<y;d=1-2*(k=='r')
      if k=='z':n=q+(f|z0)
      if k in 'jo':n=v+4*(ns[z0] if k=='j' else j)+2;d=-1;t=c|(1<<y) if k=='o' else c
     R.append([q+f,c,n,t,d])
 return R
def C(o,a,b,raw=False):
 x=a.removeprefix('-');y=b.removeprefix('-')
 o='add sub mul div mod'.split().index(o)
 if not(x and y) or set(x+y)-set('01'):raise ValueError()
 n=2*max(len(x),len(y))+2
 I=[16+2*(a!=x)+(b!=y)]+[int(i)+2*int(j) for i,j in zip(x.zfill(n)[::-1],y.zfill(n)[::-1])]+[20]
 R=M(o);f=128*(n+2)**2
 if raw:return [1,R,[I],f]
 s,t,q,h,Y=T(1,R,[I],f)
 if s:raise TimeoutError()
 if q==1004:return []
 if q<1000:raise ValueError()
 def F(k,s):
  r=''.join(str(v>>k&1) for _,v in Y[0][-2:0:-1]).lstrip('0') or '0'
  return ('-' if s and r!='0' else '')+r
 a=F(2,q&2);b=F(0,q&1)
 return [a,b] if o==3 else [b if o==4 else a]
a=sys.argv[1:];w=sys.stdout.buffer.write
if not a:w(B)
else:
 c,*a=a;z=[x.lower().removeprefix('0x').encode() for x in a];I=sys.stdin.buffer
 if c in ('decode','bind','fixed','run') and any(not q or set(q)-X for q in z):raise ValueError()
 if c in ('encode','bind','fixed'):w(b'0x'+({'bind':S,'fixed':F}[c](*z) if c!='encode' else G(I.read()))+b'\n')
 elif c=='decode':w(D(*z))
 elif c=='tmquine':w(Q())
 elif c=='tm':print(J(T(*json.load(I))).decode())
 elif c=='run':print(J(V(*z[:3],int(z[3],16))).decode())
 elif c in ('calc','machine'):print(J(C(*a,raw=c=='machine')).decode())
 else:raise ValueError()
