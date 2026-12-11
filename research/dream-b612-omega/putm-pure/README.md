# PUTM ST–Omega–Pure: complete arithmetic-on-tape candidate

Pinned baseline `d525cc4791ae97bce53422b5fa986e098dbf93aa` (Draft PR #57).
Its 2,031-byte byte-packed file and 2,349-byte ASCII file are unchanged.
All legacy verifiers and the full ST–Omega–V verifier were rerun.

**Current outcome: 2,953 literal ASCII bytes including the sole final LF.
All seven functional gates pass. The 2,048-byte gate does not: 905 bytes
remain.** This is the smallest verified fully functional ASCII artifact
in the recorded packaging search, not an optimality claim. It is a standalone
one-line shell quine using only an ordinary shell and Python 3 standard
library. It needs no project files, outbound network, or external modules.
The binary tape quine image is its own machine output and is not loaded from
elsewhere. A fuel limit is not a proof of non-halting.

## What changed from V

The previous V interpreter drove multiply/divide in Python. Here `machine`
exports the **actual fixed finite transition table** and the tape frame.
`calc` runs that table in a single invocation of the ordinary TM stepper
used also by `tm`, by the universal indexed language's tape leaf, and by
`tmquine`. There is no separate operand arithmetic primitive in the
stepper. The table compiler loops over a fixed finite alphabet and control
states, not over the given operands or their magnitude. The same table bytes
are used for all input widths and signs for each operator. Python's
arithmetic adapter only packs a frame, sets an operational fuel limit,
invokes that stepper once, and formats the resulting tape and halt state.
Selection between signs, carry/borrow, multiplication and division loops,
compare-and-subtract decisions, and both result signs occur in transitions.
The program numbering, s-m-n construction and expression evaluator remain
part of the host encoding and indexed interface. This release does not claim
they are packaged as one standalone flattened tape table.

## Arithmetic argument

The arithmetic machine uses a four-track tape (A, B, Q and F; 16 column
symbols) with least-significant column first, padded to width W = 2n+2
where n is the longer operand's bit length before stripping leading zeros.
Four possible left marker symbols encode the two signs; the right marker is
distinct. The dispatcher consults the left marker in the initial
transition. Each ordinary low-to-high sweep uses a state flag for carry,
borrow, or whether a 1 was seen. A descending shift operation seeks the
right marker, then scans toward the left marker with one remembered bit.
Rewind states return to an operand-independent start position without
changing bit columns. These are all deterministic transitions of the
exported table. Unassigned state/symbol pairs halt rather than being
guessed to converge.

- **Add/subtract.** Each carry or borrow maps two input bits and the flag to
  the new flag and output bit; induction over bit position gives the correct
  low prefix plus the carry/borrow into the next position. For differing
  effective signs the first subtraction compares magnitudes; final borrow
  selects the reversed subtraction and opposite sign. Subtraction changes
  the effective sign of B in the fixed dispatcher.
- **Multiply.** Maintain `Q + A*B = abs(inputA*inputB)`. The low bit of B
  selects whether A is added into Q. The following shifts `A <<= 1` and
  `B >>= 1` preserve the invariant, and B strictly decreases until zero.
- **Divide/remainder.** Reject zero via a finite zero-test sweep. Starting
  with `F=1`, double B and F until B exceeds A. B is then the divisor
  times F. Traverse lower factors by shifting F and B right; terminate
  once F vanishes. At each visited factor, shift Q left and append the
  result of a compare-and-subtract. The residual stays nonnegative; before
  each conditional subtraction it is below twice the working divisor,
  so one subtraction is enough. After the final factor 1 it is less than
  the original divisor, with `input dividend magnitude = Q*divisor + A`.
  Quotient orientation comes from sign parity and the remainder from the
  dividend sign. This is truncation toward zero; negative zero renders as 0.
- **Width and termination.** Sums are below 2^(n+1); Q in multiplication is
  at most (2^n−1)^2, and the multiplicand after its last left shift is below
  2^(2n). In division the maximum doubled divisor is less than 2^(n+1)
  and the factor has at most n+1 bits. W is sufficient. There are at most
  n+1 scaling rounds, at most n descending rounds, and at most n multiply
  rounds. Every transition sweep and return uses at most 2W+3 moves and
  there are fewer than 12n+16 sweeps, so the explicit 128(W+2)^2 calculator
  budget covers the specified inputs. The bound is not asserted for
  arbitrary TM inputs.

Two loop-edge deletion counterexamples make otherwise valid multiply and
divide computations stop in a non-result state. The independent verifier
checks both table replay and CLI answers against an external integer oracle.
Finite tests alone do not establish the invariants above; these arguments
state the proof obligations and the verifier checks concrete implementations.

## Other mechanisms and boundaries

The same prefix-byte-01 Gödel encoding indexes program bytes and arbitrary
bytes; it is invertible on its image, not onto all natural numbers. The
finite-table evaluator directly embeds each deterministic single-tape TM.
The indexed expression language follows V's documented hexadecimal wire
format. Binding produces `s(p,a)` with `U(s(p,a),x) ≃ U(p,a,x)`.
For `d(z,x)=U(U(f,s(z,z),0),x,0)`, choose `e=s(d,d)`, giving
`U(e,x,0) ≃ U(U(f,e,0),x,0)`. A finite observer reports a limit when it
cannot evaluate within fuel/stack; there is no equality check for all
programs and no halting oracle.

The two-tape quine reconstructs the canonical 6,333-byte machine image
from blank tapes in 15,835 moves; re-decoding recreates all 3,235
transitions. This is identity of that reversible machine image, not of all
possible flat serializations. The shell emits its own exact bytes including
the final LF. Both artifacts are local model tools for well-formed bounded
inputs, not an untrusted-code sandbox.

## Reproduce

```sh
sha256sum -c SHA256.txt
python3 -B build_putm_pure.py
sha256sum -c SHA256.txt
env -i PATH=/usr/bin:/bin LC_ALL=C timeout -k 2s 140s python3 -B verify_putm_pure.py
sh PUTM_ST_Omega_Pure.sh | cmp - PUTM_ST_Omega_Pure.sh
sh PUTM_ST_Omega_Pure.sh calc div -1001 10
```

The last command returns `["-100","-1"]` (binary quotient and remainder).
`machine OP A B` emits a `tm` packet: `[k,rows,tapes,fuel]`.
`PURE-RUN.txt` records the observed tests: 1,065 signed cases up to
385 bits, 25 independent arithmetic table replays, 36 general TM traces,
malformed inputs, two-loop mutation tests, specialization/fixed-point
cases and both quine checks. Tested shell/locale combinations on Debian
Linux: sh, dash, Bash and Zsh under C, C.UTF-8 and zh_TW.UTF-8; no other
OS was tested. Baseline replay is in `PURE-BASELINE.txt`.

Compression was tried across source formatting and definition-order
variants and DEFLATE/zlib/LZMA/XZ. The first passing ASCII candidate was
2,962 bytes; the selected one is 2,953. Further work should target the
representation of the finite instruction algebra and its sharing with
the meta language, rather than merely re-packing the same source.
The results do not supply a lower bound of any kind.

Only this new subdirectory is added to the existing draft. No workflow,
schedule, permission, default branch, merge, or deployment change.
