"""Bounded, restartable batch supervisor. The approved catalog is not executable."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from runner import approved, read, req, run_unit
from verify import canon, sha
from audit_cycle import validate, anchor
ROOT=Path(__file__).resolve().parent
def cycle(budget, prior=None, trusted=None, root=ROOT):
    reg=approved(root)
    catalog=read(root/"admission.json")
    if prior is not None:
        validate(prior,root,reg)
        req(trusted is not None and canon(trusted)==canon(anchor(prior)))
    else: req(trusted is None)
    events=[] if prior is None else list(prior["events"])
    req(type(budget) is int and 0<=budget<=16)
    state={e["unit"]:e["status"] for e in events}
    for k,t in list(reg.items())[len(events):][:budget]:
        if any(state[d]!="halt" for d in t["depends"]): status,data="blocked",None
        else:
            data=run_unit(k,t["max_steps"],root=root)
            status=data["config"][-1]
        events.append({"unit":k,"status":status,"certificate":data,
                       "previous":sha(events[-1]) if events else sha(catalog)})
        state[k]=status
    result={"schema":2,"registry":sha(catalog),"events":events}
    validate(result,root,reg)
    return result
def main():
    p=argparse.ArgumentParser()
    p.add_argument("budget",type=int);p.add_argument("--previous");p.add_argument("--trusted-anchor")
    a=p.parse_args()
    req((a.previous is None)==(a.trusted_anchor is None))
    print(canon(cycle(a.budget,read(a.previous) if a.previous else None,
                      read(a.trusted_anchor) if a.trusted_anchor else None)).decode())
if __name__=="__main__":main()
