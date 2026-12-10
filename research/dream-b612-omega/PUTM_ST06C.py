# ST06-C: restricted effective-encoding quine; not a general self-compiler
import json,sys
def W(w):
 return [[i,0,i+1,b,1] for i,b in enumerate(w)]
def E(r):
 w=[v[3] for v in r]
 if w and w[0]==1 and all(b in (1,2) for b in w) and r==W(w):return w
 return [2]+[int(b)+1 for c in json.dumps(r,separators=(',',':')).encode() for b in format(c,'08b')]
def D(w):
 if not w or any(type(b)!=int or b not in (1,2) for b in w):raise ValueError()
 if w[0]==1:return W(w)
 if (len(w)-1)%8:raise ValueError()
 r=json.loads(bytes(int(''.join(str(b-1) for b in w[i:i+8]),2) for i in range(1,len(w),8)))
 if E(r)!=w:raise ValueError()
 return r
def U(r,k):
 if type(k)!=int or k<0:raise ValueError()
 t={};T={};q=h=0
 for a,b,c,w,d in r:
  if any(type(v)!=int or v<0 for v in (a,b,c,w)) or type(d)!=int or d not in (-1,0,1) or (a,b) in T:raise ValueError()
  T[a,b]=c,w,d
 for j in range(k+1):
  if (q,t.get(h,0)) not in T:return [v for i,v in sorted(t.items()) if v]
  if j==k:raise ValueError('budget')
  q,t[h],d=T[q,t.get(h,0)];h+=d
if __name__=='__main__':
 r=W([1,2,1,2]);w=U(r,4);assert w==E(r) and D(w)==r;print(json.dumps(w))
