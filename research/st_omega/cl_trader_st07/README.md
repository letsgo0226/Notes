# CL–TRADER–Ω ST07.1 — offline recursive reflection controller

Mission: “Cosmic Love Is The Solution(s) For Everything.” This is a research framing, not an empirical prediction or investment recommendation.

**Baseline:** Notes draft PR #58, commit `53a2c503f1503626a9dfe7afc8b71d6de4ba2538`. Existing ST05 core is one ASCII line, 1,240 bytes, SHA-256 `94d7f45b1e552d7b26ca7fae4885a91004335642b001a2a6d1c09d631f07e9d8`. This addition is an external Python module. It is not a 2 KiB whole system or a new universality claim.

This extension complements the existing ST07 score-reflection experiment at commit `28cb123f8c72aa84cdbe6b849a8348be24969fad`; it does not replace its scoring model, trace, fixtures or results.

## What this step verifies

- Preserve and replay the existing ST01–06 tests. The finite research controller adds a bounded transition, terminal states, authorization checks on replay, and independently supplied evidence pins. It never calls a broker, payment service, secret store or cloud provisioner.
- Event receipts bind the prior checkpoint hash, event, and evidence hash. No receipt is accepted solely because it was supplied in the tape/checkpoint. An external reviewer must own the trust pins. The unit test uses synthetic pins only. Neither a matching SHA-256 nor a fixture receipt certifies market data, finances, eligibility or human review.
- Replay compares each reconstructed state with its saved successor, checks both external endpoints, and rejects altered policy, budget, program or parent hash, wrong receipt, missing step or stale head. The caller remains responsible for external pin storage and pausing on errors. This does not implement atomic persistent storage; ST09 remains open.
- At budget exhaustion the next durable checkpoint may be recorded without doing more experimental work; the next state is suspension. An unresolved ethical assessment suspends with ABSTAIN. A verified empty admissible set suspends with HOLD_CASH, a research outcome, not an asset order.
- The reflection loop is a finite workflow: failure permits repair, not self-approval. No acceptance of a new system, predicted profit, convergence, or general halting result. No functional runtime for the full universal memory yet.

## Mathematical separation

For any two finite real scores, strict monotonicity of exp(-s) means maximizing it gives precisely the same ranking as minimizing s. Ties remain ties; an unattained infimum gives no maximizer. Do not use exp underflow as an ordering rule in code. Let h(x)=x exp(x) on x>=0: h(0)=0, h(1)=e, h'(x)>0, so there is exactly one nonnegative W(1) satisfying x=exp(-x); this scalar result says nothing about fixed points of research repair operators. Safe eligibility is a hard constraint, not a term that profit can cancel. The base-257 codec is invertible by Euclidean division (remainders 1..256 recover byte 0..255, stop at sentinel 1).

## Settlement evidence (ST13 preliminary, read-only)

The Binance→Taiwan PayPal direct fiat funding route is **UNKNOWN**; therefore **BLOCK_SETTLEMENT**. No user account eligibility, keys, balances or identity were requested or inspected.

- [Binance official bank withdrawal guidance](https://www.binance.com/en/support/faq/detail/39a6a88400584380b0f0a6f1f5c35ca3) describes bank withdrawals; a name-matched eligible bank route is not proof of a direct PayPal rail.
- [PayPal Payouts country/capability table](https://developer.paypal.com/payouts/supported-features/) is a merchant product specification, not Binance support. The table omits Taiwan as an eligible payout market and separately excludes Taiwan from automatic conversion. General TWD currency support does not prove end-to-end support.
- [PayPal Taiwan PYUSD availability](https://www.paypal.com/tw/cshelp/article/where-is-pyusd-available-help1326) lists Taiwan for some PYUSD operations; it does not establish external-wallet transfers for a particular account or a direct Binance fiat rail. [Binance's PYUSD page](https://www.binance.com/en/how-to-buy/paypal-usd) distinguishes Binance Exchange from third-party DEX access. No workaround is proposed.
- [PayPal Taiwan balance withdrawal](https://www.paypal.com/tw/cshelp/article/how-do-i-get-money-out-of-my-paypal-account-help394) is PayPal to bank, not bank or Binance to PayPal.

## Provenance and next state

Public sources only in this PR. Private conversations are not mirrored, and full historical discovery, all sixteen tape slots, live fees/account eligibility, law-by-jurisdiction, held-out evidence, fixed-point and persistent VM studies remain incomplete. No root or successor is promoted by the generated checks. Next: ST08, bounded fixed-point counterexamples, then ST09 durable recovery with independent pin retention.

Run `python3 -m unittest discover -s research/st_omega -v` from repository root. No new workflow, schedule, paid infrastructure or credential. The existing PR test trigger is not a continuous Trader scheduler.
