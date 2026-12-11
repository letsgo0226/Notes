# Omega-Godel Exact ST01

Baseline: 944 ASCII bytes, one LF. SHA-256: 8eb63a5e86795f5bc2a87c09ba4ccac09128a4ee1f87a99ebd139214b9ae6aea. Git blob: 49d97eee585f5ab137271408601e70d1f6055937.

Let O be the unique positive root of exp(-x)-x=0: continuity, opposite endpoint signs on [0,1], and strict decrease prove existence and uniqueness. Thus 0<O<1. For integer n, C(n)=O^n=exp(-n O). Strict decrease proves injectivity; exponent addition, subtraction and multiplication implement product, quotient and integer power exactly. Comparison reverses exponent order. Negative exponents extend the algebra beyond nonnegative Solution arguments. No numerical approximation is used.

G starts at 1 and appends digits byte+1 in base 257. Uniqueness of positional notation and repeated divmod prove inverse decoding on the image; zero digits and missing leading sentinel are invalid.

Independent local CLI checks passed: exact quine, four roundtrips (empty, A, all 256 byte values in one sequence, source), self encoding roundtrip, mul/div/pow/cmp examples. Larger batch timed out; no claim of exhaustive testing.

Next: compile integer operations and base-257 conversion to finite tape transitions, using binary carry, borrow and shift/add, then independently replay exported tables using PUTM. Host currently performs all integer arithmetic; no autonomous tape implementation or PUTM integration yet. Preserve baseline and historical cores. No workflow, schedule, permission, merge or deployment changes.
