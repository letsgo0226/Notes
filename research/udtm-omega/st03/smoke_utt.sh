#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
d="$(mktemp -d)"
trap 'rm -rf -- "$d"' EXIT
python3 -B "$base/test_utt.py"
for name in mirror-veto ucf-resource umms-parity; do
    python3 -B "$base/transform.py" "$base/specs/$name.json" > "$d/$name.json"
    python3 -B "$base/verify_transform.py" "$base/specs/$name.json" "$d/$name.json"
done
echo 'ST03 PASS: finite compiler and independent verifier; three data packages remain pending review'
