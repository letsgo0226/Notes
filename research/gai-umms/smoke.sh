#!/usr/bin/env bash
# Operates only on the checked-in synthetic fixture and a new local temporary directory.
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
fixture="$base/fixture.json"
tip=a1a7736d2e61cd66a932067b538fd8f94f1df3bd818d1136339d670143c466ac
python3 -IB "$base/runner.py" "$fixture" 3 "$tmp/partial.json"
python3 -IB "$base/runner.py" "$fixture" 45 "$tmp/resumed.json" "$tmp/partial.json"
python3 -IB "$base/runner.py" "$fixture" 48 "$tmp/full.json"
cmp "$tmp/resumed.json" "$tmp/full.json"
python3 -IB "$base/verify.py" "$fixture" "$tmp/resumed.json" "$tip"
if python3 -IB "$base/verify.py" "$fixture" "$tmp/partial.json" "$tip" >"$tmp/trunc.log" 2>&1; then
    printf '%s\n' 'FAIL: truncated checkpoint accepted against terminal pin' >&2
    exit 1
fi
printf '%s\n' 'PASS: synthetic replay, independent terminal pin, truncated-prefix rejection'
