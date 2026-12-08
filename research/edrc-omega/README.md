# EDRC–Omega ST01 prototype
A finite epistemic model inspired by Plato's distinction between appearance and reality. Inputs e,t,k are abstract nonnegative integers, not physical energy or frequency. r is an independently stipulated real conflict; h is independently stipulated harm. Neither is removed by epistemic refinement.
Run sh core.sh e t k r h; no arguments reproduce source. Run python3 verify.py for bounded checks.
Refinement F(e)=e+min(max(0,t-e),k). For k>0 iteration reaches a fixed point in finitely many steps; k=0 can stall with a nonzero gap. Higher-order candidate: change k from zero to one, preserving t,r,h. This is a proposed policy, not a universal solution.
Counterexamples: r=1 survives zero gap; h=1 survives zero gap; k=0 can stall. No theological proof, physical frequency claim or attribution of suffering to victims.
UHFPC compatibility: distinguish fixed points from substantive success; higher-order policy needs independent validation. CL–Omega compatibility: harm reduction requires separate evidence and action.
GAI–Omega integration candidate: bounded task command python3 research/edrc-omega/verify.py, no network, secrets or deployment. Scheduler registration pending inspection and review. No new scheduled workflow.
