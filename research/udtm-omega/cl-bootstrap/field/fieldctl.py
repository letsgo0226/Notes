"""Fixed-path adapter for externally anchored finite-field checkpoint replay."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from runner import read
import ff_core
from verify_field import verify,check,canonical
def advance(p,k,previous=None,anchor=None):
    if previous is not None:
        actual=verify(p,previous)
        check(anchor is not None and canonical(anchor)==canonical(actual))
    else:check(anchor is None)
    c=ff_core.F(p,k,previous)
    verify(p,c)
    return c
def main():
    a=argparse.ArgumentParser()
    a.add_argument("problem");a.add_argument("steps",type=int)
    a.add_argument("--previous");a.add_argument("--trusted-anchor")
    r=a.parse_args()
    check((r.previous is None)==(r.trusted_anchor is None))
    p=read(r.problem)
    c=advance(p,r.steps,read(r.previous) if r.previous else None,read(r.trusted_anchor) if r.trusted_anchor else None)
    print(canonical(c).decode())
if __name__=="__main__":main()
