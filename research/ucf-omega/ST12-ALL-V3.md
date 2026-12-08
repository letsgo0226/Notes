# ST12-ALL-V3 partial acceptance
SHA-256 of UTF-8 remote contents, computed with an implementation checked against the abc test vector:
```
07446dda9ed80fa7167ec80718ae290a9cd29465565a385895c21409db42f49e  README.md
153e12de7b3200593ac2f5550894991f243ef5a9bf6d042a2a5f92c65393e8c9  ST12-ALL-V2.md
9c155964fb4e6d28786b0fe3b0ecf9b76ec8ff08eb7973f629df69ffe6a956c0  core.sh
8f8a8beeac79b68fe29cc6bdf7e8164a1b6daa6f174ccb4ccc1359933ef58677  registry.json
e09379c471a1bd789d0aa0c568a8e039e05c8fb349d5d846b2f561de5b38340d  verify.py
```
Reproduce with sha256sum README.md ST12-ALL-V2.md core.sh registry.json verify.py. These are newly computed fingerprints, not comparison against a separately trusted manifest. Prior execution claims in V2 have not been independently reproduced in this review.
Public provenance candidates: PRs 46 Trader_42, 47 SRS, 48 CL-AKASHA, 49 PHILO, 50 DORA-NET, 51 PLEIADES, 52 EDRC, 53 UCF. Other registry entries remain pending; no completeness claim. PR 41 ATGC is a read-only review controller with a proposed daily schedule, not verified as GAI-Omega. No GAI branch found in returned branch listing; no scheduler changes. HOLD integration pending identity, interface, authorization and cost verification. No core changes or deployment.
