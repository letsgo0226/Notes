# ST09: effective specialization

The indexed register language contains the standard increment, zero/decrement
branch and unconditional branch with natural-valued registers and unbounded
ideal storage; this is a universal register-machine instruction set. The
implementation is a bounded interpreter with explicit call frames. Its
canonical program serialization is a sequence of minimal unsigned base-128
varints, with instruction arity determining boundaries, then sentinel Gödel
encoding. Numbering is partial on integers but specialization is total:
`s(p,a)` emits a valid wrapper for any pair of naturals, even if p is invalid.

The wrapper saves run-time x, sets registers for a and p, invokes p(a,x),
and returns the resulting register. Thus U(s(p,a),x) and U(p,a,x) compute
the same partial function, not necessarily with the same fuel or step count.
Neither constructs a Python expression from the program index. The
standalone "run" CLI is bounded even when given a looping program.

Run `python3 -B verify_putm_st09.py`; see `SHA256-PUTM-ST09.txt`.
