# UTT–Ω ST03-ALL: finite transformation candidate
Compiles explicitly stated finite Boolean predicates (threshold, parity,
indexed bit; input width 1 to 4) into deterministic single-tape transition
tables, with a hash binding the specification, machine and step bound.
No submitted code runs. Short, long and representative non-bit probe strings
do not enter the accepting state. The exhaustive verifier enumerates all bit
strings through width+1 and two invalid-symbol probes without importing
the compiler; it checks predicate value, preservation of the valid tape,
halt, bounds and pending-review status. Cyclic or arbitrary code translation
from historic sources is not established. Semantic equivalence is to the
given toy formalization, not an entire research program.

The generated unit table (canonical JSON) is at most 2048 bytes. Its shared
interpreter is the unchanged 1483-byte UDTM Quine. The metadata, verifier,
and compiler are separate; this does not prove a standalone compiler Quine
or self-bootstrap. The data-only handoff references the existing GAI #91
and ST02 catalog; the candidates do not admit themselves. Cross-workflow
freshness and transferring unreviewed jobs into a live scheduler remain out
of scope. New schedules, privileges, remote state writes and deployment
are not configured.

Reproduce:
    bash research/udtm-omega/st03/smoke_utt.sh
Covers 32 predicate specs and 1,176 case checks across valid and invalid
strings, plus altered outputs rehashed by the test, wrong source hashes,
bad schema and forged approval. A valid hash is integrity, not permission.
