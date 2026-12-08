# ST12-ALL-V2 offline acceptance
Core reconstructed locally from remote text; Git blob SHA-1 matched e753df52e482274992b3b368546506ba35b20046. SHA-256 9c155964fb4e6d28786b0fe3b0ecf9b76ec8ff08eb7973f629df69ffe6a956c0. Size 1094 bytes. Byte-exact Quine passed.
Independent local checks equivalent to verify.py passed for all 21 cases, in two batches (first 20 before outer timeout, final case separately). Invalid input rejected. No core changes.
Rows: nodes, budget, states, Pareto count, selected rule; all PASS.
```
2 0 1 1 1
2 1 2 2 1
2 2 3 2 1
2 3 4 2 1
2 4 5 2 1
2 5 6 2 1
2 6 7 2 1
3 0 1 1 1
3 1 3 3 1
3 2 6 3 1
3 3 10 4 1
3 4 15 3 1
3 5 21 3 1
3 6 28 4 1
4 0 1 1 1
4 1 4 4 1
4 2 10 6 1
4 3 20 5 1
4 4 35 6 1
4 5 56 5 1
4 6 84 6 1
```
Reproduce with python3 verify.py from this directory; allow sufficient wall time. Tests cover enumeration, deterministic output, conservation, scores, Pareto set and finite rule selection. The meta map is constant, so its fixed point is elementary, not a general hierarchical convergence result. The 17 synthetic scores repeat with period six; they are not independent SDG measures. Registry completeness, remaining file SHA-256 checks and scheduler compatibility remain open. No scheduler changes or deployment.
