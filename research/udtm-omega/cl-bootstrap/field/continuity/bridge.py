"""Deliberate Git handoff of a synthetic fixture; no network or live state writer."""
import argparse,hashlib,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from fieldctl import advance,read
from verify_field import canonical,verify,sha,check
FIX=HERE.parent/"fixture.json"
ANCHOR=HERE.parent/"reviewed-fixture-anchor.json"
def produce():
    p=read(FIX);anchor=read(ANCHOR)
    c=advance(p,2)
    check(verify(p,c)==anchor)
    return c
def consume(data, pin):
    fields={"repo","workflow","run","job","commit","prefix"}
    check(type(data) is dict and set(data)==fields and type(pin) is dict and set(pin)==fields-{"prefix"})
    check(data["repo"]=="letsgo0226/Notes" and data["workflow"]==".github/workflows/cosmic_love_tm.yml")
    check(type(data["run"]) is int and data["run"]>0 and type(data["job"]) is int and data["job"]>0)
    check(type(data["commit"]) is str and re.fullmatch("[0-9a-f]{40}",data["commit"]) is not None)
    check(canonical({k:v for k,v in data.items() if k!="prefix"})==canonical(pin))
    p=read(FIX);c=advance(p,2,data["prefix"],read(ANCHOR))
    check(canonical(c)==canonical(advance(p,4)))
    return {"producer":pin,"receipt_sha256":sha(c),"scope":"reviewed_fixture_only"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--record",type=Path);p.add_argument("--producer-pin",type=Path)
    a=p.parse_args()
    if a.record is None:
        check(a.producer_pin is None)
        print("CLFF_PREFIX_V1="+canonical(produce()).decode())
    else:
        check(a.producer_pin is not None)
        print(canonical(consume(read(a.record),read(a.producer_pin))).decode())
        print("CLFF_CROSS_RUN_PASS: reviewed producer receipt, pinned fixture, byte-identical resume")
if __name__=="__main__":main()
