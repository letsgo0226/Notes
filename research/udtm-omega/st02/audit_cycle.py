"""Checks every batch event and dense-replays each certificate; no generator imports."""
from runner import read,req
from core import V
from verify import audit,canon,sha
def anchor(checkpoint):
    return {"sequence":len(checkpoint["events"]),"registry":checkpoint["registry"],
            "sha256":sha(checkpoint)}
def validate(checkpoint,root,admitted):
    req(type(checkpoint) is dict)
    r=sha(read(root/"admission.json")); events=checkpoint.get("events")
    req(type(checkpoint) is dict and set(checkpoint)=={"schema","registry","events"}
        and type(checkpoint["schema"]) is int and checkpoint["schema"]==2 and checkpoint["registry"]==r
        and type(events) is list and len(events)<=len(admitted))
    prior={}; previous=r
    for (key,t),e in zip(admitted.items(),events):
        req(type(e) is dict and set(e)=={"unit","status","certificate","previous"}
            and e["unit"]==key and e["previous"]==previous)
        d=e["certificate"]
        if any(prior[x]!="halt" for x in t["depends"]):
            req(e["status"]=="blocked" and d is None)
        else:
            m=read(root/"units"/(key+".json"));V(m)
            req(sha(m)==t["sha256"])
            audit(m,d)
            status=d["config"][-1]; count=d["config"][2]
            req(d["unit"]==key and e["status"]==status and count<=t["max_steps"]
                and (status=="halt" or count==t["max_steps"]))
        prior[key]=e["status"];previous=sha(e)
    return anchor(checkpoint)
