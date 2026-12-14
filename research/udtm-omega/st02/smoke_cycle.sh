#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
d="$(mktemp -d)"
trap 'rm -rf -- "$d"' EXIT
python3 -B "$base/test_cycle.py"
python3 -B "$base/cycle.py" 3 > "$d/prefix.json"
python3 -B "$base/cycle.py" 16 --previous "$d/prefix.json" --trusted-anchor "$base/ci-reviewed-anchor.json" > "$d/resumed.json"
python3 -B "$base/cycle.py" 16 > "$d/full.json"
cmp "$d/resumed.json" "$d/full.json"
python3 -B "$base/cycle.py" 2 > "$d/older.json"
if python3 -B "$base/cycle.py" 1 --previous "$d/older.json" --trusted-anchor "$base/ci-reviewed-anchor.json" >"$d/rejected" 2>&1; then
  echo 'Rollback must be rejected' >&2; exit 1
fi
python3 -B - "$d/full.json" <<'PY'
import hashlib,json,sys
b=open(sys.argv[1],'rb').read()
d=json.loads(b)
s={x["unit"]:x["status"] for x in d["events"]}
assert set(s.values())=={"halt","budget","blocked"} and len(s)==10 and list(s.values()).count("halt")==8
print("ST02 PASS: two-process resume, older valid prefix rejected, eight approved finite models, terminal SHA-256",hashlib.sha256(b).hexdigest())
PY
