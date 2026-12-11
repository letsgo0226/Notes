# USTC–Omega ST01

The symbolic state L(S)=exp(-S) represents a natural-number code S. For a valid finite configuration C, G encodes canonical JSON bytes using base 257 with leading sentinel 1; D reverses that encoding. The induced transition is L ∘ G ∘ T ∘ D ∘ L^-1, with JSON serialization/deserialization understood. This is an exact symbolic conjugacy on canonical configuration codes, not a derivation of universal computation from the exponential alone.

The supplied transition table is interpreted by a Python host. Missing transitions leave the configuration unchanged. This prototype does not establish autonomous tape arithmetic, general constructive fixed points, or universal computation by the exponential alone.

Local verification: 1240 ASCII bytes, one LF, exact shell quine, self encode/decode, four round trips (empty, A, all 256 byte values, source), single step, three-step write/move/erase trace, stationary halt, exp(-42), W(1). All passed.

Local SHA-256: 94d7f45b1e552d7b26ca7fae4885a91004335642b001a2a6d1c09d631f07e9d8.

No historical files replaced. No workflow or deployment changes.
