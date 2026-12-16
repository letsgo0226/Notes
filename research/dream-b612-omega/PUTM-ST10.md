# ST10: two distinct self-reference results

1. **Constructive Kleene fixed point.** For transformer index f define a
   binary program d with d(z,x)=U(U(f,s(z,z),0),x,0), then return e=s(d,d).
   Therefore U(e,x,0) ≃ d(d,x) ≃ U(U(f,e,0),x,0). The equality is of partial
   functions in the ideal indexed language. For total computable index
   transformers this gives the usual recursion theorem; if the inner call
   diverges the bounded observer can only record a fuel limit. Malformed
   programs yield invalid, not halt proofs. The nontrivial test uses a
   transformer that makes U(e,x)=e+x while e differs numerically from U(f,e).
2. **Machine-level quine.** Encode two-tape suffix tables canonically as
   sorted JSON transition rows, then ASCII hex. An image x#p expands to
   literal-writer states for p followed by relocation of decoded table x.
   The copier suffix reverses to the first payload cell, copies to tape 2,
   writes #, reverses again, copies a second time, then halts. Its initial
   machine has p=x, so starting on two blank tapes it writes x#x itself on
   tape 2, using no host input, code introspection, or output primitive
   beyond the tape transitions. Compiling its output reproduces every
   transition of the original machine. Byte identity is of this reversible
   machine-image format, not of the separate flat-row JSON transport
   format. The independently replayed machine has 3,235 transitions and
   halts after 15,835 steps with a 6,333-byte image.

Run `python3 -B verify_putm_st10.py`; see `SHA256-PUTM-ST10.txt`.
