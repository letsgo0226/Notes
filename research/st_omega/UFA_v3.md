# UFA v3 | Taiwan PayPal balance | 2026-12-13

Run python3 research/st_omega/ufa_v3.py for the complete offline check. Run python3 -m unittest discover -s research/st_omega for regression tests.

Each live path prefix gets one edge inspection per queue turn. New prefixes join the tail. Finite simple paths only. Checkpoints are JSON-compatible and restored by reconstructing the frontier from the graph and comparing the whole state. A batch budget counts new steps only. Reconstruction incurs extra work and does not prevent rollback to a valid earlier snapshot. No background scheduler or external checkpoint store.

Ten batches of 17 new inspections matched a single pass and the independent traversal in v2. Both traversals use the same evidence labels. The ST05 shell kernel verified worst-leg aggregation for all nine routes. It cannot verify financial eligibility. Six paths include an unsupported leg, one ends at an unlisted region and two lack confirmation. Direct and external USDT remain unknown. The fixed evidence graph is not an exhaustive search of providers. No account access, transfers or live mode.

See [v2](UFA_v2.md) for the original seven hypotheses. Two new hypothetical paths extend the wallet node. Neither assumes upstream conversion or regional eligibility.

- [Kraken](https://support.kraken.com/articles/360000382423-deposits-from-and-withdrawals-to-third-parties) excludes withdrawals to third-party processors including PayPal. Deposit direction does not imply the reverse.
- [Crypto.com Exchange retail USD SWIFT](https://help.crypto.com/en/articles/8488965-retail-usd-fiat-deposit-and-withdrawal-via-swift-exchange-app) requires a linked traditional bank account. This finding applies only to this specific rail.
