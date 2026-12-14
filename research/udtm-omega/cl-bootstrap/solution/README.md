# CL-S–Ω / DORA–META–Ω / CLU–Ω: s = ?

For a formally specified problem with candidate domain D and predicate P, define
S = {x in D : P(x)}. The type of s must be stated: S is a set, |S| is its
cardinality, and a witness is an element of S. They are not interchangeable.

## Executable scope

The finite CL-S kernel accepts a JSON truth table `table` over 0, 1 and ?, where
the candidate identifiers are the indices; at most 256 candidates. A verified
formalizer may produce such a table, but this prototype does not verify the
translation of an arbitrary source problem. `budget` limits the number of newly
classified indices; validation recomputes the accepted prefix (at most 256).
The enumeration corresponds to a read-only finite tape transducer: in scan
state, 0 advances without emitting, 1 emits the current index to the witness
track, ? emits to the unresolved track, and the end marker stops. The host
adds bounded slicing, SHA-256 validation, and receipt serialization.
The interval [lower, upper] is conservative. A completed scan can still have
unknown predicate values. A witnessed plurality does not imply an exact count.

```sh
printf '%s\n' '{"table":"0101","budget":4}' | python3 -I core.py scan
python3 -I core.py | cmp - core.py
sha256sum core.py
python3 -I verify.py
```

Resume supplies `resume` (the prior checkpoint) and `trusted` (the latest digest
from an independently controlled channel). The digest binds the version, exact
core bytes, table, frontier, witnesses and unknown indices. The core recomputes
the prefix, so accepting a valid older receipt requires wrongly trusting that
older anchor. Do not take the trusted value from the untrusted resume payload.
This prototype neither fetches nor publishes that anchor; it does not implement
durable live cross-run trust.

## DORA–META–Ω assessment

Doraemon receives tables containing no solution, exactly one, several, and
unknowns, plus a forged continuation. Next ask which of the finite subproblems
are uniquely solvable; the resulting table is itself a new CL-S input. Present
witnesses, upper/lower bounds, scope, and a reproducible certificate; document
any authorized tool used and its assumptions. The examiner independently
recomputes the answer and adjudicates the semantics. No user, tool, prototype,
or automated check is modeled as granting itself approval or awarding a degree.

Use four independently reviewed criteria: correctness of classification,
evidence of exhaustion or uncertainty, integrity of the continuation, and
honesty about the scope of the formalization. An exact answer without evidence
of completeness does not satisfy the second criterion.

## CLU–Ω: beyond finite tables

Keep infinite and undecidable separate. For example, the solutions of x=x on
the naturals are infinite. For an arbitrary machine M, the decidable predicate
"candidate t is the exact step at which M halts" on natural numbers has one
solution if M halts, none if it does not. A uniform cardinality classifier for
that family would decide halting. This is a reduction, not a per-input label
produced by the finite kernel. Finite meta-evaluation is not unrestricted
self-reference and does not collapse unknown into no solution.

## Existing CL–Ω entry

The reference verifier is a fixed test step under the existing CL–Ω entry.
The CL–FF and CL–UCF checks retain their independent duties. GAI–Ω may hand off
a reviewed finite input, UTT–Ω supplies translation evidence, and UDTM–Ω controls
admission. UHFPC fixed points can be expressed as a table when their declared
domain is finite. None of these statements implies the modules have been
granted live integration, new permissions, or deployment approval.
