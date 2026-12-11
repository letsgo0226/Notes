# ST08-B: autonomous unsigned binary arithmetic

Each tape cell is a six-track bit column (64 symbols) between distinct end
markers. The compiler enumerates the same finite transition table regardless
of operand width. Once initialized the engine only reads one symbol, looks up
a rule, writes one symbol and moves one cell. Python carries no operand value
through a step and computes no part of the numerical answer at runtime outside
the transition rules. The Python compiler uses bitwise arithmetic to build rules
from the finite alphabet. The output adapter reads binary, with no integer
arithmetic for results.

* Addition/subtraction scan low to high with carry/borrow, then reset head.
  Final borrow rejects unsigned underflow.
* Multiplication maintains accumulator + multiplicand × multiplier equal
  to the input product. It consumes the multiplier's low bit, conditionally
  adds, then shifts the registers. Each iteration halves the multiplier.
* Division doubles divisor D and factor F until D > remaining A, then works
  high-to-low. At every level D = input divisor × F; conditional subtraction
  keeps original dividend = Q × divisor + A. At the last subtraction
  opportunity F=1, hence 0 ≤ A < divisor on exit. Zero divisor is rejected.
* With n=max operand widths, 2n+2 cells prevent overflow of intermediate
  doubles, partial products, and sums. The host sweep budget is an operational
  bound, not a claim about arbitrary TM halt times. Unlimited input is not a
  security boundary; use an OS time/memory limit for unfamiliar inputs.

Independent replay uses a distinct dense tape, plus Python arithmetic as an
external oracle only. Run `python3 -B verify_putm_st08b.py`. SHA-256 in
`SHA256-PUTM-ST08-B.txt`.
