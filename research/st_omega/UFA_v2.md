# UFA v2 | Taiwan PayPal balance, 2026-12-13

Run python3 research/st_omega/ufa_v2.py for each path and its evidence.
The seven simple paths are hypotheses in a finite hand-built graph, not seven available services. No account data, money movement or automatic route activation. The input is a hypothetical Binance USDT balance. No actual trading profit has been established.

| Last leg | Paths | Finding |
|---|---:|---|
| Bank top-up (direct bank, via MoonPay or via Coinbase) | 3 | [PayPal TW HELP114](https://www.paypal.com/tw/cshelp/article/help114?locale.x=zh_TW) excludes this top-up. A linked card purchase is distinct. |
| MoonPay sale to PayPal | 1 | [Withdrawal methods](https://support.moonpay.com/en/articles/384613-supported-withdrawal-methods-for-selling-cryptocurrency) excludes rest of world. Taiwan is outside the listed US, UK and EUR groups. |
| Coinbase fiat to PayPal | 1 | [Regional FAQ](https://help.coinbase.com/en-sg/coinbase/getting-started/add-a-payment-method/paypal-faq) does not list Taiwan. Country and legal name must match. |
| Direct or external wallet | 2 | No confirmed compatible same-owner settlement API or matching USDT rail. |

Unsupported outranks unlisted, then unknown. Only explicit model evidence, same-owner and API flags pass the fixture checks. The graph does not authenticate documentary evidence. Recheck region, asset, network, API rights, fees and compliance before any later feasibility assessment. Payouts funded by another PayPal balance are disconnected. Even a positive synthetic path is blocked. No changes to v1, the kernel, workflows or schedules.
