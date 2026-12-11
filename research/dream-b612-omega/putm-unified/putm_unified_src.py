import sys,json
X=b'0123456789abcdef'
def T(n,R,I,f):
 M={tuple(r[:n+1]):r[n+1:] for r in R}
 if n<1 or f<0 or len(I)!=n or len(M)!=len(R) or any(len(r)!=2+3*n or min(r)<-1 or min(r[0],r[n+1])<0 or max(r[-n:])>1 for r in R) or any(v<0 for b in I for v in b):raise ValueError()
 h=[0]*n;B=[dict(enumerate(b)) for b in I];q=t=0
 while (r:=M.get((q,*(b.get(i,-1) for b,i in zip(B,h))))) is not None and t<f:
  q=r[0];t+=1
  for j,b in enumerate(B):
   i=h[j];v=r[j+1];h[j]+=r[n+1+j]
   if v==-1:b.pop(i,None)
   else:b[i]=v
 return [int(r is not None),t,q,h,[sorted(b.items()) for b in B]]
def V(p,x,y,f):
 if f<0:raise ValueError()
 F=[];g=None
 while 1:
  if g is None:
   b=D(p)
   if b[:1]==b't':
    n,R=json.loads(b[1:]);I=[list(bin(int(v,16))[2:].encode()) for v in (x,y)]
    l,t,q,h,Y=T(n,R,(I+[[]]*n)[:n],f);f-=t
    if l:return [1]
    z=format(int(bytes(c for _,c in Y[-1]),2),'x').encode()
   else:g=iter(b.split(b'.'));s=[]
  if g is not None:
   c=next(g,None)
   if c is not None:
    if not f:return [1]
    f-=1;q,z=W((),c,x,y)
    if q==3:
     b=s.pop();k=s.pop();p=s.pop();F.append((g,s,x,y));x,y=k,b;g=None;continue
    if q==2:z=S(s[-2],s[-1]);del s[-2:]
    s.append(z);continue
   z,=s
  if not F:return [0,'0x'+z.decode()]
  g,s,x,y=F.pop();s.append(z)
def E(q,b,n,w=-1,d=1):return [q,b,-1,n,b,w,d,int(w>=0)]
def A():
 R=[]
 def e(*a):R.append(E(*a))
 for h in X:
  e(0,h,1,h);e(1,h,1,h)
  e(6,h,6);e(8,h,8,h)
 for i,h in enumerate(b'suxy',2):
  e(0,h,i+8);e(i+8,256,i if i<4 else 16-2*i)
 e(1,256,9);e(6,256,8);e(8,256,9)
 return R
def L(s,h=range(256)):
 R=[]
 for q,x in enumerate(s):
  for c in (-1,256,*h):
   if x==-3:R.append(E(q,c,q+(c<0),-1,1 if c<0 else -1))
   if x==-2 and c==1 or x==-1 and c==256:R.append(E(q,c,q+1))
   if x==-1 and 0<=c<256:R.append(E(q,c,q,c))
   if x>=0:R.append(E(q,c,q+1,x,0))
 return R
def W(s,*a,raw=False):
 I=[v for w in a for v in (*w,256)]
 f=[2,L(s) if s else A(),[I,[]],len(I)+len(s)+1]
 if raw:return f
 _,_,q,_,Y=T(*f)
 b=bytes(v for _,v in Y[1])
 if not s:
  if q not in (2,3,9):raise ValueError()
  return q,b
 if q!=len(s):raise ValueError()
 return b
def Q():
 s=(-3,-1,35,-3,-1);r=L(s,b'0123456789abcdef')
 x=bytes(v%256 for v in s).hex().encode();n=len(x)+2
 r=[[i,-1,-1,i+1,v,-1,int(i<n-1),0] for i,v in enumerate((*x,256,256))]+[[q+n,a,b,k+n,c,d,i,j] for q,a,b,k,c,d,i,j in r]
 return bytes(v for i,v in T(2,r,[[],[]],6*n)[4][1])
H=lambda b:b.hex().lstrip('0').encode() or b'0'
K=lambda a:bytes.fromhex((b'0'*(len(a)%2)+a).decode())
def G(b,raw=False):
 x=W((1,-1),b,raw=raw)
 return x if raw else H(x)
def D(x,raw=False):return W((-2,-1),K(x),raw=raw)
def S(p,a,raw=False):
 x=W((1,-1,46,-1,*b'.x.u'),p,a,raw=raw)
 return x if raw else H(x)
def F(f,raw=False):
 x=W((1,-1,*b'.x.x.s.0.u.y.0.u'),f,raw=raw)
 if raw:return x
 d=H(x)
 return S(d,d)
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
def N(a):
 z=[x.lower().removeprefix('0x').lstrip('0').encode() or b'0' for x in a]
 if any(set(w)-set(X) for w in z):raise ValueError()
 return z
a=sys.argv[1:];w=sys.stdout.buffer.write
if not a:w(B)
else:
 c,*a=a;I=sys.stdin.buffer;raw=c=='plan'
 if raw:c,*a=a
 z=N(a) if c in ('decode','bind','fixed','run') else []
 if c=='encode':v=G(I.read(),raw)
 elif c=='decode':v=D(*z,raw=raw)
 elif c in ('bind','fixed'):v={'bind':S,'fixed':F}[c](*z,raw=raw)
 elif c=='word' and raw:v=W((),a[0].encode(),*N(a[1:]),raw=True)
 elif c=='tmquine':v=Q()
 elif c=='tm':v=T(*json.load(I))
 elif c=='run':v=V(*z[:3],int(z[3],16))
 else:v=C(*a,raw=c=='machine') if c in ('calc','machine') else None
 if type(v)==bytes:w((b'0x'+v+b'\n') if c in ('encode','bind','fixed') else v)
 elif v is not None:print(json.dumps(v,separators=(',',':')))
 else:raise ValueError()
