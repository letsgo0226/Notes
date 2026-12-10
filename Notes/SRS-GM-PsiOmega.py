from fractions import Fraction as F
from itertools import product
import json

# A finite common constraint interface, not a universal physical theory.
def solve(domain, constraints):
    remaining=list(domain); trace=[]
    for name, predicate in constraints:
        before=len(remaining)
        remaining=[x for x in remaining if predicate(x)]
        trace.append([name,before,len(remaining)])
    return remaining,trace

def main():
    domain=list(product([F(-1,12),F(0),F(1,12)],repeat=3))
    rules=[('stirling',lambda x:12*x[0]==1),('zeta',lambda x:12*x[1]==-1),('sphere',lambda x:x[2]==-x[1]),('compatibility',lambda x:x[0]==x[2])]
    accepted,trace=solve(domain,rules)
    assert accepted==[(F(1,12),F(-1,12),F(1,12))]
    assert solve(accepted,rules)[0]==accepted
    # Closed semantic tableau for P, P -> Q, not Q.
    branches=[{'P':True,'Q':False}]
    leaves=[[(k,v),literal] for b in branches for literal in [('P',False),('Q',True)] for k,v in [ (literal[0],b[literal[0]]) ]]
    assert all(a[0]==b[0] and a[1]!=b[1] for a,b in leaves)
    # Independent exhaustive truth valuation check of the entailment.
    assert not any(p and (not p or q) and not q for p,q in product([False,True],repeat=2))
    assert solve(domain,rules+[('contradiction',lambda x:x[0]==0)])[0]==[]
    print(json.dumps({'accepted':[[str(v) for v in x] for x in accepted],'trace':trace,'fixed_point':True,'tableau_closed':True,'inconsistent_case_empty':True}))

if __name__=='__main__':main()
