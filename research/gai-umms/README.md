# GAI–UMMS bounded verifier, stage 1
Candidate in Notes draft #55. Preserves the existing cron, event definitions,
job timeout and regression steps; adds one 15-second synthetic verification
step to the existing ubuntu-latest job. On branch push the added step is
limited to research/mirror-sip-omega. No job, service, schedule, artifact, cache,
credential, or paid dependency added. Checkout is pinned to an existing
reviewed GitHub Actions version and does not persist its credentials. The
job only requests contents:read. The Python research core makes no network
requests, has no generic task executor and never runs registry-supplied code.

Reproduce locally from the repository root:
    timeout -k 2s 15s env -i PATH=/usr/bin:/bin LC_ALL=C bash research/gai-umms/smoke.sh
    python3 -B research/gai-umms/test_offline.py

The smoke check compares same-job resumption and uninterrupted output byte for
byte, has a fixed independent expected tip for the synthetic fixture and rejects
a shortened prefix when checked against that terminal tip. It does not claim
cross-run trusted storage, arbitrary task execution, time travel, real data,
or independence from human review. provenance.json is a public research
inventory, deliberately non-executable, not a completeness claim.
No integration of actual finance, personal data, secrets, devices, or signals.
Original 2 KiB cores are not patched. Review is required before merging
and before considering any cross-run checkpoint input.
