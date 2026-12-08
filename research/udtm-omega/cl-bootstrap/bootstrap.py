"""Compose only fixed reference evidence and bounded Quine receipts, offline."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from runner import read,req,run_unit
from verify import audit
sys.path.insert(0,str(HERE.parent/"st03"))
from transform import transform
from verify_transform import check
sys.path.insert(0,str(HERE.parent/"st02"))
from cycle import cycle
import cl_core
from verify_boot import LABELS,canon,h,verify
def example():
    p=HERE.parent/"st03/specs/ucf-resource.json"
    spec=read(p)
    chain=cycle(16)
    dora=run_unit("dora-support",8)
    time=run_unit("umms-time",8)
    for k,item in (("dora-support",dora),("umms-time",time)):
        machine=read(HERE.parent/"units"/(k+".json")); audit(machine,item)
    items=[read(HERE.parent/"st02/historical-map.json"),chain,check(spec,transform(spec)),
           dora,time,{"source_sha256":h(cl_core.Q())}]
    return [[k,"evidence",h(canon(v))] for k,v in zip(LABELS,items)]
def advance(manifest, budget, prefix=None, trusted=None):
    program=cl_core.Q()
    if prefix is not None:
        actual=verify(manifest,program,prefix)
        req(trusted is not None and canon(trusted)==canon(actual))
    else:req(trusted is None)
    out=cl_core.F(manifest,budget,prefix);verify(manifest,program,out)
    return out
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("steps",type=int);parser.add_argument("--resume");parser.add_argument("--trusted-anchor")
    a=parser.parse_args();req((a.resume is None)==(a.trusted_anchor is None))
    m=example()
    print(canon(advance(m,a.steps,read(a.resume) if a.resume else None,read(a.trusted_anchor) if a.trusted_anchor else None)).decode())
if __name__=="__main__":main()
