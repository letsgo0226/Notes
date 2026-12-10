# SRS-GM-PsiOmega v0.1

For a finite domain D and total predicates C_i, define F(X)={x in X: all C_i(x)}. F is contractive, monotone and idempotent on subsets of D. Sequential filtering computes F exactly; every accepted candidate is retained at every step. Empty output denotes inconsistency within D, not universal impossibility.

Local run: `python3 Notes/SRS-GM-PsiOmega.py` passed. Candidate counts 27 -> 9 -> 3 -> 1 -> 1; accepted tuple (1/12,-1/12,1/12). Reapplication unchanged. Added contradictory constraint gives empty output. The specific tableau P, P implies Q, not Q closes on both branches; exhaustive four valuations confirm entailment.

This is a shared finite constraint-interface experiment, not integration of the original GM or PSAITM implementations. The constants and tableau are prescribed, not discovered. No general tableau parser, higher-order fixed point, independent external review, physical theory generation or universal computability result. Original SH Quine retained; this extension is separate Python standard-library code, not itself a Quine. Next: independent certificate verifier, generic propositional tableau, version-pinned interfaces, counterexamples and regression tests. No merge, deployment, paid resources or permission expansion.
