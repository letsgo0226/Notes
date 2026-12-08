#!/usr/bin/env bash
set -euo pipefail
dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$dir/test_continuity.py"
python3 -B "$dir/self_probe.py"
if [[ -e "$dir/record.json" || -e "$dir/producer-pin.json" ]]; then
  python3 -B "$dir/bridge.py" --record "$dir/record.json" --producer-pin "$dir/producer-pin.json"
else
  python3 -B "$dir/bridge.py"
fi
