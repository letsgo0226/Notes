# PUTM ST–Omega–V: verified complete one-line quine

Baseline: `8579d352ff01e23c0dd49ded7714d1b415cb98f2` in Notes Draft #57.
Baseline source, build, and seven verifiers were rerun and remain untouched.
This directory keeps both V artifacts next to their source and evidence.

- **PUTM_ST_Omega.sh: 2,031 bytes**, including the final LF, with no NUL or CR.
  A byte-packed shell line; it is not ASCII or valid UTF-8 text. Git stores it
  verbatim as binary. Download the original bytes; do not paste it through a
  text editor. Use `sh PUTM_ST_Omega.sh`. Tested with Debian 13 sh/dash/bash,
  under both C and C.UTF-8. No claim about untested shells or transports.
- **PUTM_ST_Omega_V_ascii.sh: 2,349 bytes**. Same capability and CLI in an
  ASCII shell line; this variant does **not** meet 2 KiB.
- Both need only a shell and Python 3 with its standard library (tested 3.13.5,
  zlib 1.3.1). No sibling file, key, download, command from decoded data, or
  external tool is used at runtime. Source and verifier are for building and
  audit only. Python is the host runtime, not counted as embedded file bytes.

## Seven acceptance gates

| Gate | Concrete implementation |
| --- | --- |
| Finite TM transitions | One sparse-tape deterministic stepper, with explicit fuel and distinguishable halt/limit, supports any finite transition table in the documented format. A one-tape table encodes an ordinary deterministic TM directly. |
| Binary arithmetic | Signed binary add, subtract, multiply, quotient and remainder. Add/sub carry/borrow is an actual three-tape transition table run on that same stepper; multiplication/division orchestrate repeated table sweeps with finite digit-scan, shift, test and append operations. |
| Reversible Gödel encoding | Prefix byte 01 followed by the original bytes interpreted big-endian. Decoding rejects outside the image. The same codec indexes meta-programs. |
| s-m-n | A first-argument binding is constructed as a program expression in that shared numbering. |
| Constructive Kleene fixed point | Builds the diagonal program and then specializes it to its own index. Tests compare behavior of distinct indices, and distinguish a bounded prefix from a proof of divergence. |
| Machine-level self-reconstruction | A two-tape machine on blank input reconstructs its reversible machine image byte-for-byte, and compiling that image again regenerates every table row. This is not a claim of byte identity for a separate flat JSON serialization. |
| Shell self-reconstruction | With no arguments either shell file emits itself byte-for-byte, including its one terminating line feed. |

There is no bigint operation on arithmetic operands: parsing and formatting
are on bit strings; calculation inside a transition-rule constructor uses
only single digits and carry/borrow. Mul/div control is an explicit host
sweep orchestrator, not a single pre-expanded flat transition table. For
multiplication, each next multiplier digit doubles the accumulator by a
shift, then conditionally adds the multiplicand. For division, each digit
appends to the remainder, after which at most one subtraction suffices
because the previous remainder is less than the divisor. This constructs
the quotient and maintains the dividend-prefix identity. Division truncates
toward zero; the remainder has the dividend's sign or is zero. Zero divisor
returns an empty result. The verifier found an initial carry-width bug;
an extra addition column fixes it and exhaustive signed small cases guard it.

The common generator is the shared transition stepper plus the reversible
program numbering, not a claim of theoretical minimality. No halting oracle.
This is a local model for well-formed inputs, not an untrusted-input sandbox.
Finite fuel counts tape transitions and expression entries, not CPU/memory;
Python stack exhaustion also returns a limit for the meta-interpreter.

## Interface

```sh
sh PUTM_ST_Omega.sh calc div -1001 10   # ["-100","-1"]
printf 'abc' | sh PUTM_ST_Omega.sh encode
sh PUTM_ST_Omega.sh decode 0x1616263
sh PUTM_ST_Omega.sh | cmp - PUTM_ST_Omega.sh
```

The V wire format is versioned separately; use the parent directory for the
earlier CLI. The raw `tm` mode reads JSON `[k,rows,tapes,fuel]`, starting at
state/head(s) zero with blank −1. A row is state, k read symbols, next state,
k write symbols, k moves in −1/0/1. The response is JSON
`[limited,steps,state,heads,tapes]`; each result tape is sorted coordinate
and symbol pairs. No rule means halt. `tmquine` emits the exact restored
6,333-byte machine image, independently replayed in 15,835 moves.

For indexed programs `pack` reads a JSON expression and emits its canonical
index as hex. `run p x y fuel`, `bind p a`, and `fixed f` take hex naturals.
A successfully evaluating expression returns `[0,"0x..."]`; a limit gives
`[1]`. The expressions `[0,"0x..."]`, `[1]`, `[4]` mean literal, first
input, second input; `[2,p,a]` builds a specialized index, evaluating p and a
first. `[3,p,a,b]` evaluates all three then calls indexed program p(a,b).
`[5,k,rows]` is a tape-program leaf: for k≥3 it receives the input binary
words as ASCII symbols on the first two tapes and returns a binary word read
from the last. In the ideal unbounded language that leaf admits arbitrary
partial computable functions from two naturals. Specialization constructs
`s(p,a): x ↦ U(p,a,x)` for all natural indices, with invalid programs remaining
undefined. Set `d(z,x)=U(U(f,s(z,z),0),x,0)`; then `e=s(d,d)` has
`U(e,x,0) ≃ U(U(f,e,0),x,0)`, equality of partial functions, not numeric
identity of the indices.

The tape image is canonical `hex(sorted suffix table)#literal hex payload`.
Decoding expands a literal-writer prefix plus the relocated suffix. The
suffix copies the literal onto a second tape twice with a # between; the
literal is chosen to be the exact hex encoding of that suffix. Therefore,
from blank tapes the machine emits its whole image in its own tape symbols.
No input file, introspection or host output primitive is used in the machine.

## Reproduction

Run from this directory:
```sh
sha256sum -c SHA256.txt
python3 -B build_putm_v.py binary
python3 -B build_putm_v.py
sha256sum -c SHA256.txt
env -i PATH=/usr/bin:/bin LC_ALL=C timeout -k 2s 90s python3 -B verify_putm_v.py
(cd .. && env -i PATH=/usr/bin:/bin LC_ALL=C timeout -k 2s 25s sh verify_putm_omega_all.sh)
```

Verifier uses an independent numerical oracle, an independent tape simulator,
separate empty working directories (only the respective shell artifact), and
two-generation self-reproduction checks. All additions are on the existing
draft branch. No schedule, Actions dispatch, budget, permission, default
branch, merge, or deployment change.
