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
 R=[[q,z,z,q+1,z,35 if q==2 else z,d,int(q==2)] for q,d in enumerate((-1,1,-1,1,0))]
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
def M(o):
 rows=[]
 for z in range(4):
  sa=z>>1;sb=(z&1)^(o=='sub')
  p=('+012cc' if sa==sb else '-012c1 -102dd') if o in ('add','sub') else (
   'z010c1 j01032 +20233 l00044 r01000' if o=='mul' else
   'z010e1 o03022 -01435 l01144 l03322 r03066 z030c7 r01088 l02299 -014a5 -010bb o02055')
  p=p.split();L=16+z;N=20;u=1+64*z
  def E(i):return u+4*i+(3 if i<len(p) and p[i][0]=='r' else 0)
  def W(i):return u+4*i+2
  sg=sa if o in ('add','sub') else sa^sb
  rows.append([0,L,E(0),L,1])
  for i in range(15):
   q=W(i)
   for v in range(16):rows.append([q,v,q,v,-1])
   h=(1000+2*(sg^(i==13))+sa) if i<14 else 1004
   rows.append([q,L,E(i) if i<len(p) else h,L,1 if i<len(p) else 0])
  for i,(k,*g) in enumerate(p):
   a,b,w,f0,f1=map(lambda s:int(s,16),g);dest=(f0,f1);q=u+4*i
   for f in range(2):
    j=q+f
    if k=='r':rows.append([j,L,E(f0),L,1])
    else:rows.append([j,N,W(dest[f]),N,-1])
    for v in range(16):
     b0=v>>b&1;d=v>>w&1;h=f;t=v
     if k in '+-':
      x=(v>>a&1)+(1-2*(k=='-'))*(b0+f);h=int(x<0 or x>1)
      if w<4:t=v^(d^(x&1))<<w
     if k in 'lr':h=b0;t=v^(b0^f)<<b
     if k=='z':h=f|b0
     if k in 'jo':
      rows.append([j,v,W(dest[b0] if k=='j' else f0),v|(1<<b) if k=='o' else v,-1]);continue
     rows.append([j,v,q+h,t,-1 if k=='r' else 1])
   if k=='r':
    for v in range(16):rows.append([q+3,v,q+3,v,1])
    rows.append([q+3,N,q,N,-1])
 return rows
def C(o,a,b,raw=False):
 x=a.removeprefix('-');y=b.removeprefix('-')
 if o not in ('add','sub','mul','div','mod') or not(x and y) or set(x+y)-set('01'):raise ValueError()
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
 return [a,b] if o=='div' else [b if o=='mod' else a]
a=sys.argv[1:];w=sys.stdout.buffer.write
if not a:w(B)
else:
 c,*a=a;I=sys.stdin.buffer
 if c in ('encode','pack'):print(hex(G(I.read()) if c=='encode' else P(json.load(I))))
 elif c=='decode':w(D(int(a[0],16)))
 elif c=='tmquine':w(Q())
 elif c=='tm':print(J(T(*json.load(I))).decode())
 elif c in ('calc','machine'):print(J(C(*a,raw=c=='machine')).decode())
 else:
  a=list(map(lambda x:int(x,16),a))
  print(J(V(*a)).decode() if c=='run' else hex({'bind':S,'fixed':F}[c](*a)))
