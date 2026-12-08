"""Bounded offline entry point; historical quines remain unchanged."""
import json,sys,subprocess
from pathlib import Path
from tt_guard import validate
def check(raw):
    if len(raw)>16384:return ["unknown",None]
    try:
        request=json.loads(raw)
        if not validate(request):return ["unknown",None]
        p=subprocess.run(["sh",str(Path(__file__).with_name("tt.sh")),"check"],input=json.dumps(request)+"\n",text=True,capture_output=True,timeout=2,check=True)
        return json.loads(p.stdout)
    except (ValueError,TypeError,RecursionError,OSError,subprocess.SubprocessError):
        return ["unknown",None]
if __name__=="__main__":
    print(json.dumps(check(sys.stdin.buffer.read(16385))))
