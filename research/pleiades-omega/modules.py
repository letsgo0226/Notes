"""Synthetic research metrics only; no real-world recommendations."""
import itertools
MODULES=("CL","MUSIC","LIFE","PEACE","EDU","UFO","GAI","WORLD")
def evaluate(x):
    if len(x)!=3 or any(type(i)!=int or not 0<=i<=4 for i in x) or sum(x)>6:
        raise ValueError("invalid allocation")
    h,s,e=x
    return dict(CL=min(h,s,e),MUSIC=s,LIFE=h,PEACE=min(h,s),EDU=e,UFO=6-sum(x),GAI=min(s,e),WORLD=min(h,s,e))
def frontier():
    v=[x for x in itertools.product(range(5),repeat=3) if sum(x)<=6]
    # Compare equal-budget allocations separately to avoid rewarding inactivity.
    v=[x for x in v if sum(x)==6]
    def f(x):
        m=evaluate(x)
        return (m["LIFE"]+m["EDU"],m["PEACE"],m["WORLD"])
    return [x for x in v if not any(all(a>=b for a,b in zip(f(y),f(x))) and f(y)!=f(x) for y in v)]
if __name__=="__main__":
    import json
    print(json.dumps({"frontier":frontier(),"modules":MODULES}))
