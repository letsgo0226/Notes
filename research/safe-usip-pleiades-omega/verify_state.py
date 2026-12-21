from protocol import *
from itertools import product
count=allowed=0
for budget,nonce,revoked,stopped in product(range(4),range(3),(False,True),(False,True)):
 s=State(budget,nonce,revoked,stopped)
 for n,c,v,cons,a,scope,valid in product(range(4),range(-1,5),(1,2),(False,True),range(5),('simulate','physical'),(False,True)):
  m=dict(nonce=n,cost=c,version=v,consent=cons,approvals=a,scope=scope)
  t,ok=transition(s,m,sign(m) if valid else 'bad')
  expected=valid and not(revoked or stopped) and n==nonce and v==1 and cons and a in (2,3) and scope=='simulate' and c in range(1,budget+1)
  assert ok==expected
  assert t== (State(budget-c,nonce+1,revoked,stopped) if ok else s)
  if ok:assert transition(t,m,sign(m))==(t,False)
  count+=1;allowed+=ok
 for e in ('stop','revoke','reset','upgrade'):
  t=control(s,e);assert t.budget==s.budget and t.nonce==s.nonce and (not s.stopped or t.stopped) and (not s.revoked or t.revoked)
print(count,allowed,count-allowed,'PASS')
