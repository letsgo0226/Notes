# CL–SB–Ω: bounded self-bootstrapping research

This is a research candidate, not a solver for all problems. No s, target
program, or candidate implementation is supplied to the generator. A fixed,
reviewable instruction language and an independent finite experiment are
supplied instead. The benchmark is successor on inputs 0..4; it is not a
definition of Cosmic Love or a criterion of computational universality.

## Enumeration and computation

Let C(a,b)=(a+b)(a+b+1)/2+b. The empty program is coded by 0; prepend instruction
u to program v with code 1+C(u,v). The second component of its inverse is
always smaller than the original positive code, so decoding terminates.
Instruction 2C(r,j)+0 increments register r and falls through; instruction
2C(r,j)+1 decrements a positive register r and falls through, otherwise it
jumps to j. The machine starts with input in register 0 and all other registers
zero. Leaving the instruction list halts with register 0 as output. Search
ordinal i decodes C(program,fuel), not just a candidate. Idealisations that
remove the finite guard enumerate every such pair after finitely many rounds.
This exact shell build bounds ordinals at 8192 and new pairs per scan at 128.

An interpreter for this machine model can express arbitrary finite Turing
transition tables in principle. Encode the two sides of a tape as two
base-B stacks with nonzero symbol digits; an empty stack supplies blank.
Increment and guarded decrement loops implement multiplication by a constant
and division with remainder by repeated counting. Registers hold the stacks
and scratch values; finite control dispatches on the stored state and top
digit. A permanently zero register gives an unconditional jump. This is an
unbounded model simulation argument, not an inference from successor tests,
not a certificate for any s, and not an ability of the capped scan to run
without limit.

## Reproducible use

    sh core.sh | cmp - core.sh
    sh core.sh self
    printf '%s\n' '{"steps":128}' | sh core.sh search
    python3 -I verify.py
    python3 -I verify.py --full-replay

The source Gödel number uses a sentinel byte followed by exact source bytes.
Quine output gives a syntactic fixed point. Separately, runtime fixed points
are witnessed only where the candidate halts and p(x)=x; the CL–S bridge
classifies the finite table with unknowns preserved. The evidence distinguishes
timeout/unknown, concrete refutation, and finite agreement. Finite agreement
never approves the candidate. The independent verifier includes a program
that fits every benchmark and fails on x=5.

## State, reflection, and integration

A checkpoint commits the exact core, ordinal, ordered evidence chain, and
counts. Restore accepts only the independently supplied current SHA-256;
passing an old record with its own hash is not evidence that it is current.
The independent verifier recomputes the chain from genesis. Static test pins
are not a live source of trust, and no live storage, scheduler or network is
enabled here.

Use the same finite-program encoding to investigate bounded descriptions of
search, validation or proposed repairs. The current verifier is independently
written host code; translation and preservation of the full searcher or
verifier in the candidate language remain open. Exact self-output is not
proof of semantic self-verification, and changing the core invalidates its
previous receipts. Candidate repairs are data, not self-applied updates.

The CL–Ω entry tests these changes alongside CL–S, CL–FF, CL–UCF and the existing
GAI/UTT/UDTM fixtures. CL–S has an actual fixed-point-table test bridge.
DORA–META reviews claims rather than granting degrees; UHFPC is an existing
finite fixed-point comparison model, not a source of automatic approval.
CL–GS and CL–0 may supply independently reviewed candidate generation and
canonicalisation evidence; no adapter to those modules was verified here.
Nothing loads unreviewed programs as host code or changes admissions.
