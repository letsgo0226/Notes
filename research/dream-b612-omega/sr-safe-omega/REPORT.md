# SR-SAFE-Omega ST01
Offline finite-map prototype. S={0,...,m-1}, 1<=m<=64. A validated map f has exactly m entries in S. Thus f(S) is contained in S; induction gives closure under every finite iteration. A finite catalog A of validated maps of equal dimension and a validated index map h preserve membership in A. This is a restricted higher-order closure model, not arbitrary self-modification or physical safety certification.

The mode operation evaluates a damped complex scalar using nominal Schumann frequencies; it does not control hardware. In exact arithmetic the magnitude is exp(-s-g*t), so -log(abs(z))-g*t recovers s when parameters are known. Floating-point recovery is not universally exact. No physical universal computation is established.

Tests: 1114 finite transitions, 1024 catalog transitions, 135 magnitude references, 7 rejected inputs; shell quine equality and unknown-command rejection. Core: 1214 ASCII bytes. SHA-256: 3e486ef376fe45ae5f649e4189e69fc4727c57587031d6b72f75f5ecbeed470f.

Run python3 verify.py. No hardware interface, network, deployment or experiments. The command allowlist is not an OS sandbox. Resource exhaustion and arbitrary external modification are outside the proof. Historical SR cores are not replaced. GitHub submission is conditional on workflow safety review.
