# CL-FF SELF × CONTINUITY
The UTT probe formalizes a single inverse-image question about the finite
field itself: composition [1,0,0,0] then [1,0,2,3] on two-bit assignments.
The preimage of 1 is exactly all inputs with at least one 1, so an existing
UTT compiler emits a candidate TM and its independent finite verifier
checks it. Mismatching source semantics refuse the handoff. This is not a
translation of the entire interpreter or an automatic approval.

A two-run synthetic rehearsal uses the existing public standard-runner
workflow. Producer prints the fixed, non-private test prefix to its normal
job log. A reviewer/authorized operator extracts the marker from the exact
GitHub producer repo/workflow/run/job/head SHA, then versions the tiny data
record with a separate producer metadata pin in the draft branch. The next
push run reads it using the already-reviewed static fixture anchor, rejects
mismatched metadata and older/tampered bytes, and compares continuation with
an uninterrupted run. The external operator is responsible for verifying
identity via GitHub; the two local metadata files alone are not an
authenticated service or a production freshness oracle.

Only the versioned record path is added to the existing push path filter.
No new cron, job, runner, permission, artifact/cache upload or paid dependency.
Autonomous cross-workflow selection/writing remains unimplemented. All original
cores, 41 existing tests, and output of the prior entry remain in place; four
new tests use the same 15-second aggregate bound.
