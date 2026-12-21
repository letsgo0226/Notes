# PLEIADES–Omega vOmega (research prototype)
A fictional ideal-civilization research model, not evidence of extraterrestrial civilization.
Run locally: `python3 verify.py`. No dependencies beyond Python and POSIX shell.
The core provides source reconstruction, reversible base-257 encoding, equal-tempered pitches and a bounded Pareto search. The score enumerator supports arbitrary finite alphabets within explicit resource limits; it is not a universal audio synthesizer.
## Eight module interfaces / roadmap
| Module | Scope | Status |
|---|---|---|
| CL | ethical objectives and source continuity | prototype |
| MUSIC | finite symbolic scores and pitch generation | prototype |
| LIFE | health and harm indicators | proposed |
| PEACE | conflict and harm indicators | proposed |
| EDU | learning access and outcomes | proposed |
| UFO | fiscal constraints and welfare | proposed |
| GAI | bounded research task handoff | proposed |
| WORLD | Pareto frontier | toy prototype |
WORLD uses synthetic allocations x=(health, shared services, education), each 0..4, total <=6; objectives (2x0+x1,2x2+x1,-sum(x)). These are illustrative, not empirical welfare measures. No unique optimum or convergence is claimed.
## GAI integration proposal
Register an opt-in task invoking verify.py with a 30-second timeout and a small JSON result; record commit SHA and verifier output, reject invalid state, no secrets or network access. Existing scheduler must be inspected before any integration. No workflow or schedule is added here. No deployment, merge, spending, permission changes, or private material.
Independent verifier means separate implementation, not independent human review. Tests must be run before acceptance.
