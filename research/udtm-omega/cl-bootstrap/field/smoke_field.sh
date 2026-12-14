#!/usr/bin/env bash
set -euo pipefail
dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
d="$(mktemp -d)"
trap 'rm -rf -- "$d"' EXIT
python3 -B "$dir/test_field.py"
python3 -B "$dir/fieldctl.py" "$dir/fixture.json" 2 > "$d/part.json"
python3 -B "$dir/fieldctl.py" "$dir/fixture.json" 2 --previous "$d/part.json" --trusted-anchor "$dir/reviewed-fixture-anchor.json" > "$d/resume.json"
python3 -B "$dir/fieldctl.py" "$dir/fixture.json" 4 > "$d/full.json"
cmp "$d/resume.json" "$d/full.json"
cat "$d/full.json"
echo 'CL-FF PASS: finite composition, all preimages, anchored replay'
