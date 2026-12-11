# PUTM ST–Omega–Unified: verified intermediate candidate

Pinned base: `503ac568fd90612a352bbb4160b2c00da7970cea` (Draft PR #57).
All historical files remain unchanged. In particular, the 2935-byte
Minimal and 3375-byte Minimal–Tape remain available. No workflow,
schedule, rights, deployment, or merge changes.

`PUTM_ST_Omega_Unified.sh` is a 3,492-byte standalone ASCII shell quine (including LF). It keeps
the seven functions of Minimal–Tape and adds a fixed finite-state
postfix **word transducer**, with observable transition packets. It does
not meet the 2048-byte gate. It also does not yet implement nested
universal program evaluation as a single autonomous finite-state
machine. These are separate open gates.

## Common transition mechanism

All ordinary transitions use one function, T, over sparse tapes,
including generic user-supplied tables, the signed arithmetic machine,
the byte-recipe compiler's output and the new postfix word machine.
The word machine and the constructor recipes now share the same
two-tape transition form, packet assembler and output collector.
There is no Python if/elif interpreting word content as x/y/literal.
`plan word TOKEN X Y` exports the complete fixed table and its input
tape; x/y/literal selection and validation happen by ordinary rows.
`plan encode|decode|bind|fixed` and `machine OP A B` still expose
the exact construction and arithmetic tables.

The host still frames the words using dot separation, transports a
postfix stack, and services the tape's two request states: 2 requests
specialization and 3 requests an indexed call. The specialization
itself, Gödel byte transformation and both diagonal constructions are
performed on tape by the same T. Call-stack transport, indexed
program dispatch, and representation conversion are not on tape. The
current public budget continues to count one tick per postfix word
plus ordinary indexed TM transitions, not the internal finite
transducer expansions. Constructor work has a separate explicit
length-derived bound. The host does not do operand arithmetic for
add, sub, mul, div, or mod.

## Correctness argument and limits

1. **T:** Starting with a row-key dictionary, each iteration looks up
   exactly the current state and scanned symbols; the writes and
   head offsets give the next configuration. Induction on the step
   counter yields the same configuration as table semantics. Duplicate
   rows are rejected. Exhaustion with a next transition is distinct
   from halting; a missing transition at the exact budget still halts.
2. **Word transducer:** Its input is TOKEN, 256, X, 256, Y, 256. State 1
   has copied a nonempty hex prefix; it writes the next hexadecimal byte
   unchanged or finishes in state 9 on 256. For x/y/s/u, a dedicated
   intermediate state consumes a required 256, so no token with a
   trailing byte is accepted. x goes straight to the copy state;
   y skips X before copying Y. s/u terminate in request states 2/3
   without writing the output tape. Any incomplete or unknown word
   halts outside 2, 3, 9. Each transition advances the input cursor;
   the packet's `len(input)+1` budget suffices. The table is independent
   of token, operand widths, and values.
3. **Arithmetic:** The fixed row program is inherited from Pure.
   Addition/subtraction preserve the low-bit prefix with carry/borrow.
   Multiplication preserves Q+A*B by the shift/add update; division
   descends scaled factors and retains a nonnegative residual. Output
   satisfies dividend = divisor*quotient + remainder; quotient is
   truncated toward zero and the remainder has the dividend sign.
   Zero divisor returns no pair. Independent tests replay real rows.
4. **Index operators:** Gödel encode writes byte 01 followed by its
   payload, decode requires 01 and copies the remainder. This proves a
   bijection onto the encoding image. The bind recipe writes
   `p.a.x.u` under the Gödel marker, so S(p,a)(x) = p(a,x). The
   diagonal constructor produces
   d(z,x) = U(U(f,S(z,z),0),x,0); e=S(d,d) then satisfies
   U(e,x,0) ≃ U(U(f,e,0),x,0) as partial behaviors. No syntax
   identity, termination oracle, or equality under arbitrary identical
   finite fuel is implied.
5. **Two quines:** The shell outputs the exact original bytes, including
   LF and a successful second generation. The two blank tapes output
   the reversible 21-byte image `fdff23fdff#fdff23fdff`; loading
   that output reconstructs all 100 rows. This is image identity, not
   byte identity of historical expanded-table encodings.

The structural bottleneck is the host-side continuation frame and
dynamic indexed call path. A bounded next experiment should put frame
words onto a stack tape and implement push/pop/return as ordinary
rows. The key test is a nested application that suspends a caller and
returns to exactly its former program and argument tapes. It must
not replace arithmetic with host operations or claim minimality from
compression measurements.

## Reproduce

Run from this folder with POSIX-style sh and Python 3 (standard library
only). The complete disclosed source is `putm_unified_src.py`.
The standalone quine contains its decoder and every payload byte;
build and verifier files are not runtime dependencies.

```sh
sha256sum -c SHA256.txt
python3 -B build_putm_unified.py
sha256sum -c SHA256.txt
env -i PATH=/usr/bin:/bin LC_ALL=C timeout 200 python3 -B verify_putm_unified.py
sh PUTM_ST_Omega_Unified.sh | cmp - PUTM_ST_Omega_Unified.sh
sh PUTM_ST_Omega_Unified.sh plan word y a7 b8 | sh PUTM_ST_Omega_Unified.sh tm
```

Arithmetic oracle, TM replay, small lexicon exhaustion, deleted-edge,
malformed-word and nested-budget counterexamples are independent of
the implementation's step function. Logs contain actual finite test
results and regression runs, not a claim of proof by testing. The first
verified word-transducer layout used 3,508 bytes; factoring the
two-tape packet assembly reduced it to 3,492 bytes. This is a
measured candidate comparison, not a lower bound.
