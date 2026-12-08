from itertools import product, permutations

def dag(edges):
 remaining=set(range(4))
 while remaining:
  roots={v for v in remaining if not any(b==v and a in remaining for a,b in edges)}
  if not roots:return False
  remaining-=roots
 return True
pairs=[(a,b) for a in range(4) for b in range(4) if a!=b]
orders=[{v:i for i,v in enumerate(p)} for p in permutations(range(4))]
n=0
for bits in product((0,1),repeat=12):
 e=[p for p,b in zip(pairs,bits) if b]
 expected=any(all(o[a]<o[b] for a,b in e) for o in orders)
 assert dag(e)==expected
 n+=expected
assert n==543
# Triangle inequality for two successive mirror errors.
for x,y,z in product(range(-4,5),repeat=3):
 assert abs(x-z)<=abs(x-y)+abs(y-z)
# Identical biased mirrors can agree while both are wrong.
assert abs(0-0)==0 and abs(5-0)>1
# Finite resource and time transitions, no reset.
for b,t,end,c in product(range(5),repeat=4):
 if 0<c<=b and t<end:
  assert 0<=b-c<b and t<t+1<=end
print('4096 graphs, 543 DAGs; 729 error triples; 1 common-bias counterexample; 625 resource/time cases PASS')
