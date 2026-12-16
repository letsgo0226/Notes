from PUTM_ST06C import *
from itertools import product
n=0
for k in range(9):
 for tail in product((1,2),repeat=k):
  w=[1,*tail];r=W(w)
  assert U(r,len(w))==E(r)==w and D(w)==r
  n+=1
for r in [[[0,0,1,1,2]],[[0,0,1,1,0],[0,0,2,2,1]],[[0,0,1,-1,1]],[[0,0,True,1,1]]]:
 try:U(r,10)
 except ValueError:continue
 raise AssertionError(r)
assert D(E([[0,0,1,2,1]]))==[[0,0,1,2,1]]
print(n,'restricted quines; 4 invalid rules')
