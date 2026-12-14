#!/usr/bin/env bash
# Sole CL integration entrypoint. No caller-selectable commands or paths.
set -euo pipefail
test "$#" -eq 0
dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$dir/../../.." && pwd)"
cd "$root"
bash research/gai-umms/smoke.sh
python3 -B research/udtm-omega/test_udtm.py
python3 -B research/udtm-omega/runner.py --batch
bash research/udtm-omega/st02/smoke_cycle.sh
bash research/udtm-omega/st03/smoke_utt.sh
bash research/udtm-omega/cl-bootstrap/smoke_bootstrap.sh
bash research/udtm-omega/cl-bootstrap/field/smoke_field.sh
bash research/udtm-omega/cl-bootstrap/field/continuity/smoke_continuity.sh
python3 -B research/udtm-omega/cl-bootstrap/field/network/test_network.py
python3 -I research/udtm-omega/cl-bootstrap/solution/verify.py
python3 -I research/udtm-omega/cl-bootstrap/self/verify.py
python3 -B research/udtm-omega/cl-bootstrap/verify_entry.py
