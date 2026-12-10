#!/usr/bin/env bash
set -euo pipefail
dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
d="$(mktemp -d)"
trap 'rm -rf -- "$d"' EXIT
python3 -B "$dir/test_bootstrap.py"
python3 -B "$dir/bootstrap.py" 3 > "$d/prefix.json"
python3 -B "$dir/bootstrap.py" 3 --resume "$d/prefix.json" --trusted-anchor "$dir/reviewed-test-pin.json" > "$d/resume.json"
python3 -B "$dir/bootstrap.py" 6 > "$d/full.json"
cmp "$d/resume.json" "$d/full.json"
python3 -B "$dir/bootstrap.py" 2 > "$d/stale.json"
if python3 -B "$dir/bootstrap.py" 4 --resume "$d/stale.json" --trusted-anchor "$dir/reviewed-test-pin.json" >"$d/rejected" 2>&1; then exit 1; fi
cat "$d/full.json"
echo 'CL bootstrap PASS: anchored split replay, rollback rejected, self always pending'
