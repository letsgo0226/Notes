"""Checks public module membership; never interprets the manifest as commands."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
P=Path(__file__).resolve().parent
entries=[
 ("CL-Ω","bootstrap_candidate","research/udtm-omega/cl-bootstrap/cl_core.py"),
 ("CL-FF-Ω","bounded_fixture","research/udtm-omega/cl-bootstrap/field/ff_core.py"),
 ("GAI-Ω","bounded_fixture","research/gai-umms/smoke.sh"),
 ("UTT-Ω","finite_semantics","research/udtm-omega/st03/smoke_utt.sh"),
 ("UDTM-Ω","bounded_fixture","research/udtm-omega/test_udtm.py"),
 ("UMMS-Ω","bounded_fixture","research/udtm-omega/units/umms-time.json"),
 ("TMaaDU","bounded_fixture","research/udtm-omega/st02/smoke_cycle.sh"),
 ("CL-S-Ω","bounded_cardinality","research/udtm-omega/cl-bootstrap/solution/core.py"),
 ("DORA-META-Ω","assessment_pending_review","research/udtm-omega/cl-bootstrap/solution/README.md"),
 ("CL-UCF-Ω","offline_network_fixture","research/udtm-omega/cl-bootstrap/field/network/net_core.py"),
 ("CL-SB-Ω","bounded_self_bootstrap","research/udtm-omega/cl-bootstrap/self/core.sh"),
 ("Schumann Machine","canonical_baseline_unknown",None)]
def require(ok):
 if not ok: raise ValueError("CL entry verification failed")
def report():
 read=(P/"modules.json").read_bytes()
 require(len(read)<=8192)
 x=json.loads(read)
 expected={"schema":1,"entrypoint":"research/udtm-omega/cl-bootstrap/ci.sh",
           "authorization":"research_validation_only",
           "modules":[dict(id=a,state=b,file=c) for a,b,c in entries],
           "not_activated":["auto_admission","cross_workflow_autonomous_resume","production_schedule"]}
 require(json.dumps(x,sort_keys=True)==json.dumps(expected,sort_keys=True))
 digests={}
 for k,state,f in entries:
  if f is None:continue
  src=ROOT/f
  require(src.is_file() and not src.is_symlink() and src.stat().st_size<=65536)
  digests[k]=hashlib.sha256(src.read_bytes()).hexdigest()
 for f in (P/"cl_core.py",P.parent/"core.py",P/"field/ff_core.py",P/"field/network/net_core.py",P/"solution/core.py"):
  b=f.read_bytes()
  require(len(b)<=2048 and b.count(b"\n")==1)
  require(subprocess.check_output([sys.executable,"-IB",str(f)],timeout=3)==b)
 shell=P/"self/core.sh"
 raw=shell.read_bytes()
 require(len(raw)<=2048 and raw.count(b"\n")==1)
 require(subprocess.check_output(["sh",str(shell)],timeout=3)==raw)
 return {"manifest_sha256":hashlib.sha256(read).hexdigest(),"module_sha256":digests,
         "research_validation_only":True,"schumann":"canonical_baseline_unknown"}
if __name__=="__main__":
 print(json.dumps(report(),sort_keys=True,ensure_ascii=False))
 print("CL canonical entry PASS: fixed modules only, six exact Quines, unknown preserved")
