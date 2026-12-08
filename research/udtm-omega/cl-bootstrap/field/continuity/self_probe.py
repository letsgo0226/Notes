"""One field question compiled to TMaaDU; a probe, not a whole-field compiler."""
import sys
from pathlib import Path
p=Path(__file__).resolve()
sys.path.insert(0,str(p.parents[1]))
from fieldctl import advance
from verify_field import verify,check,sha
sys.path.insert(0,str(p.parents[3]/"st03"))
from transform import transform
from verify_transform import check as check_tm
def probe(problem=None,threshold=1):
    if problem is None:problem={"n":4,"ops":[[1,0,0,0],[1,0,2,3]]}
    field=advance(problem,4);verify(problem,field)
    check(problem["n"]==4)
    target=field[3][1][1]
    spec={"schema":1,"width":2,"predicate":"count_ge","parameter":threshold,"example":"01"}
    truth=[i for i in range(4) if sum(map(int,format(i,"02b")))>=threshold]
    check(target==truth)
    package=transform(spec)
    cert=check_tm(spec,package)
    return {"field_sha256":sha(problem),"target":1,"cases":cert["cases"],
            "prototype_sha256":cert["prototype_sha256"],"admission":"pending_review"}
if __name__=="__main__":
    import json
    print(json.dumps(probe(),sort_keys=True))
