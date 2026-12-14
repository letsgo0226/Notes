# UDTM–Ω / TMaaDU, v0.1
Notes Draft #55. Each approved unit is a finite deterministic transition table
with an initial state and tape. Format: [state, tape, [[state, read, next,
write, move], ...]]. The blank is underscore; move is -1, 0 or 1. Missing
transition halts. No external commands, callbacks, network or opaque code
from the submitted data. This is bounded simulation, not a halt oracle.

The one-line Python core is self-reproducing and supports exact byte/natural
Gödel encoding with a 4096-byte demo input limit. Validators, finite review
fixtures, scheduling, audit, provenance and tests are outside the 2 KiB
core. Existing cores and provenance stay intact.

The approved index pins each canonical machine digest, a per-unit budget and
earlier dependencies. Listing the index needs no scanning of untrusted files.
Adding an approved unit changes its data and reviewed admission index, not
YAML. Direct CLI runs individual test machines independently; --batch honors
dependencies, isolates rejected and incomplete units, and never retries an
unknown machine. GAI retry is a synthetic state machine, not a live retry
mechanism. Four fixtures demonstrate authorization gate truth values, bounded
retry trace, forward unary-clock replay, and bounded toy support reduction.
DORA and UMMS fixtures are not full research modules; the linked provenance
catalog remains an inventory, not runnable data.

Resume: `python3 -B research/udtm-omega/runner.py umms-time 2 > step.json`.
Then pass the step file to `--resume` and its canonical envelope SHA-256
(from a separate trusted approved source) to `--trusted-pin` with the
remaining budget. The independent dense tape verifier replays from the
beginning to verify a checkpoint before the interpreter resumes from its
saved state. Replaying is bounded. This verifies against the supplied anchor,
not the inherent freshness of an arbitrary digest. Trusted predecessor choice
and an approved durable cross-workflow store remain pending. No state uploaded
or downloaded; no autonomous live cross-workflow resumption.

Local tests: `timeout -k 2s 15s env -i PATH=/usr/bin:/bin LC_ALL=C python3 -B research/udtm-omega/test_udtm.py`.
Existing GAI step continues to run the first smoke test with the same job,
events, permissions, and aggregate 15s timeout; also runs UDTM tests inside
that budget. No new schedule, workflow, service, credentials or paid resource.
No deploy/merge approval is represented by any synthetic bit.
