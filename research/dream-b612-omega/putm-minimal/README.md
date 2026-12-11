# PUTM ST–Omega–Pure–Minimal

Baseline `b834e8e13fe8e16f7be705986f815dfdfb49d92e`, Draft PR #57.
All earlier cores are preserved, including the 2,953-byte Pure release.

| Artifact | ASCII bytes, including final LF | Scope |
|---|---:|---|
| `PUTM_ST_Omega_Pure_Minimal.sh` | 2,935 | Smallest fully functional candidate verified in this stage; host postfix decoder with same finite-tape arithmetic. |
| `PUTM_ST_Omega_Pure_Minimal_Tape.sh` | 3,375 | One scheduler for postfix and table steps, with tape-run Gödel, specialization, and fixed-point constructors. |

Both are actual standalone ASCII one-line shell quines, with no sibling
files, network, or external modules. They need a POSIX-style shell and
Python 3 standard library. The smaller artifact is 18 bytes below the
baseline but **887 bytes above 2 KiB**. The tape-scheduled artifact is
larger, not a size-qualified release. There is no optimality or
undecidability claim.

## Structural changes

The minimal core replaces the recursive JSON expression *tree* with a
postfix word algebra, and consolidates arithmetic instruction expansion
around a single finite transition ledger. Input/output still supports
JSON packets for the generic table simulator. The tape artifact additionally
replaces both evaluation loops with one explicit trampoline: postfix
instructions and ordinary table moves both dispatch from the same
step loop and consume the same user-computation fuel. The tape simulator
handles a tagged table frame; the word evaluator pushes and pops its own
frame records. These are still two tagged instruction forms, not a claim
that universal evaluation of every postfix program was compiled to one
flat finite table. The construction transducers call the very same driver
with independent, length-bounded framing budgets.

The signed arithmetic calculation never iterates on values in a Python
host routine. The adapter constructs a framed four-track tape and calls
the generic stepping driver once. The table compiler enumerates a fixed
finite alphabet and fixed control states per opcode, independent of
operand width, value, and sign; the sign marker selects the initial
branch on tape. True bits, carry/borrow, rewinds, shifts, comparisons,
arithmetic loops, and result sign decisions are ordinary table transitions.
`machine OP A B` returns exactly the table and input tape used by `calc`.
The local VM does not run shell or Python supplied by the input.

Arithmetic invariants are unchanged from Pure: multiplication preserves
`Q+A*B=|inputA*inputB|` while halving B each round. Division scales the
divisor to above the dividend and descends predetermined bit factors; the
residual is never negative and after factor 1 is less than the divisor.
Four tracks of width `2*n+2` (n is longest input magnitude length) suffice
for intermediates. Addition/subtraction keep the prefix invariant with
carry/borrow. Division truncates toward zero and the remainder has the
dividend sign. Zero divisor returns an empty result. The finite replay
tests are not a proof in place of these invariants.

## Tape-level constructors

A byte recipe uses -1 to copy a delimited word, -2 to check and skip a
leading marker byte 01, -3 to rewind, and ordinary bytes as literals.
An input-tape separator uses symbol 256, outside the byte alphabet.
A recipe is compiled to deterministic finite rows. Data bytes may be any
value 0–255, including zero. The same recipe compiler runs on the shared
two-tape driver in the Tape variant. The shell performs hexadecimal wire
parsing/formatting; it does not compute the content written by these
constructors.

- Gödel encode prepends 01 on an output tape then copies the word.
  Decode checks and removes 01 by transition. This is a bijection onto
  its image, not onto all natural numbers.
- Indexed programs are Gödel numbers of dot-separated postfix words.
  Lowercase hexadecimal words push literals. `x,y` push the first and
  second arguments; `s` pops a, p and pushes the specialty index
  (S(p,a)); `u` pops b, a, p and applies p(a,b). A program starting
  with byte `t` is a JSON `[tape_count,rows]` table leaf, which supplies
  the ideal language with ordinary universal deterministic TM evaluation.
- The recipe for `S(p,a)` writes the program `p.a.x.u` with the Gödel
  marker, where p and a are literal hexadecimal words. Evaluated on x,
  it calls p(a,x); the specializer constructs an index without running p.
- The first fixed-point recipe writes `f.x.x.s.0.u.y.0.u`, call its
  index d. It computes d(z,x) = U(U(f,S(z,z),0),x,0).
  A second tape recipe generates e = S(d,d), proving equality of
  partial behaviors U(e,x,0) and U(U(f,e,0),x,0); it does not prove
  the indices are equal or that either terminates. Bounded execution has
  a distinct limit result.
- Tape mode `plan encode|decode|bind|fixed` exports the actual finite
  transition packet. For `plan fixed`, the exported packet is the d
  construction; replay `plan bind d d` for the second construction.
  Independent table replay in the verifier checks both.

## Dual quine

A recipe image is `hex(recipe)#payload`, with payload a literal ASCII
hex word (not hex-decoded by the loader). The recipe is five bytes
(FD, FF, 23, FD, FF: rewind, copy, emit #, rewind, copy), and the
payload equals the hex spelling of that recipe. The loader writes payload plus
two separator symbols to the first tape, starting from two blank tapes.
The recipe writes payload twice to the second tape, with # between,
restoring the exact 21-byte image after 61 moves. Decoding the emitted image
reconstructs all 100 finite rows. This is true identity in the new recipe
format, not byte identity in the old 6,333-byte expanded-table numbering.
The Shell Quines separately emit their own original file bytes including LF.

## Replay

```sh
sha256sum -c SHA256.txt
python3 -B build_putm_min.py
python3 -B build_putm_min.py --tape
sha256sum -c SHA256.txt
env -i PATH=/usr/bin:/bin LC_ALL=C timeout -k 2s 180s python3 -B verify_putm_min.py
sh PUTM_ST_Omega_Pure_Minimal.sh calc div -1001 10
sh PUTM_ST_Omega_Pure_Minimal_Tape.sh | cmp - PUTM_ST_Omega_Pure_Minimal_Tape.sh
```

Both new files share CLI `encode`, `decode`, `tm`, `tmquine`, `calc`,
`machine`, `bind`, `fixed`, and `run p x y fuel` (hex indices/arguments/fuel).
The old JSON-expression programs use the preserved old entry. These are
bounded local model tools, not an untrusted-input sandbox. Tested in clean
directories with individually isolated artifacts; sh, dash, Bash, and
Zsh in C, C.UTF-8 and zh_TW.UTF-8 on Debian. No claim for untested systems.

`MIN-BASELINE.txt` and `MIN-LEGACY.txt` record the baseline and every
other checked-in historical verifier in this research directory.
`MIN-RUN.txt` records the new arithmetic, table, constructor, and
self-reconstruction checks. `MIN-COMPRESSION.txt` records the measured
packing choices after structural changes. Next unresolved size problem:
a compact common instruction encoding for both frame forms without
reintroducing host arithmetic. No workflows, permissions, schedules,
deployments, or default branch changes.
