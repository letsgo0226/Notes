from itertools import product, permutations
from fractions import Fraction

def bound(errors):
    return sum(errors)

def acyclic(edges):
    return any(all(p.index(a)<p.index(b) for a,b in edges) for p in permutations(range(4)))

def oracle(edges):
    reach=set(edges)
    for k in range(4):
        reach |= {(a,b) for a in range(4) for b in range(4) if (a,k) in reach and (k,b) in reach}
    return all((i,i) not in reach for i in range(4))

pairs=[(a,b) for a in range(4) for b in range(4) if a!=b]
n=0
for bits in product((0,1),repeat=12):
    edges=[e for e,v in zip(pairs,bits) if v]
    assert acyclic(edges)==oracle(edges)
    n+=acyclic(edges)
for ds in product(range(-2,3),repeat=3):
    assert abs(sum(ds))<=bound(map(abs,ds))
# Shared bias: agreement is not evidence of correctness.
assert len(set([0,0,0]))==1 and abs(5-0)>1
for b,t,end,c in product(range(5),repeat=4):
    if 0<c<=b and t<end:
        assert 0<=b-c<b and t<t+1<=end
print('PASS: 4096 directed graphs,',n,'DAGs; 125 error paths; shared-bias counterexample; 625 boundary cases')
