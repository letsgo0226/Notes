# ST07: finite-state base-257 digit conversion; not a TM quine.
import sys,json
# Tape symbols: blank=0, byte b represented by b+1.
# Output: leading digit 1 followed by byte+1 digits, shifted right.
def rules():
 r=[[0,0,2,1,1]]
 for b in range(1,257):
  r.append([0,b,b+2,1,1])
  r.append([b+2,0,2,b,1])
  for c in range(1,257):r.append([b+2,c,c+2,b,1])
 return r
# State 2 has no transitions: halt.
def run(r,x,k):
 T={(a,b):(c,w,d) for a,b,c,w,d in r};t=dict(enumerate(x));q=h=0
 for j in range(k+1):
  if (q,t.get(h,0)) not in T:return [v for i,v in sorted(t.items()) if v]
  if j==k:raise ValueError('budget')
  q,w,d=T[q,t.get(h,0)];t[h]=w;h+=d
if __name__=='__main__':
 print(json.dumps(run(rules(),[b+1 for b in bytes.fromhex(sys.argv[1])],len(sys.argv[1])//2+1)))
