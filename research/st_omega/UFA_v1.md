# UFA Ω v1 — Taiwan route study, 2026-12-13

Offline evidence graph for a Binance USDT source and a Taiwan PayPal balance. No account reads, transfers, payment objects or deployment. The graph checks specified hypotheses only. It cannot discover new providers or prove that no other routes exist.

Run inside research/st_omega with the captured Binance public spot ticker:

    echo '{"symbol":"BTCUSDT","price":"48499.99000000"}' | python3 ufa_v1.py

The ticker only exercises input normalization. A price supplies no evidence of fills, settled profit or funds. Unknown remains unknown. Settlement is unconditionally blocked, even for a synthetic all-YES graph.

| Path | Result | Missing evidence |
|---|---|---|
| Direct | UNKNOWN | Official same-owner payout API and Taiwan eligibility |
| Bank top-up | UNSUPPORTED | [PayPal TW HELP114](https://www.paypal.com/tw/cshelp/article/help114?locale.x=zh_TW) excludes balance top-ups. Card-funded purchases are distinct. |
| External USDT | UNKNOWN | Matching asset, network, deposit endpoint and eligibility on both sides |

[PayPal Payouts](https://developer.paypal.com/payouts/fees/) needs sender funding. It is disconnected from the Binance source. [Binance capital API](https://developers.binance.com/docs/wallet/capital/withdraw) does not by itself establish destination support. Review official evidence before changing any flags. No change to the research controller, core or schedules.
