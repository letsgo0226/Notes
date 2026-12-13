"""Offline evidence graph. No payment payloads, credentials or network."""
import json
import re
from decimal import Decimal

SOURCE = "Binance:USDT"
TARGET = "PayPal:TW:balance"
EDGES = (
    (SOURCE, TARGET, "UNKNOWN", "No verified direct settlement API"),
    (SOURCE, "bank:fiat", "UNKNOWN", "Conversion and account eligibility unverified"),
    ("bank:fiat", TARGET, "NO", "PayPal TW HELP114 excludes balance top-up"),
    (SOURCE, "external:USDT", "UNKNOWN", "Network and withdrawal eligibility unknown"),
    ("external:USDT", TARGET, "UNKNOWN", "No verified matching USDT deposit endpoint"),
    ("PayPal:funded_sender", TARGET, "UNKNOWN", "Separate funding source"),
)


def normalize(quote):
    if type(quote) is not dict or set(quote) != {"symbol", "price"}:
        raise ValueError("expected a public ticker only")
    price = quote["price"]
    if (quote["symbol"] != "BTCUSDT" or type(price) is not str
            or not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,8})?", price)
            or Decimal(price) <= 0):
        raise ValueError("invalid quote")
    return dict(kind="market_quote", base="BTC", quote="USDT", price=price)


def paths(edges):
    stack = [([SOURCE], [], [])]
    while stack:
        nodes, flags, reasons = stack.pop()
        if nodes[-1] == TARGET:
            state = ("UNSUPPORTED" if "NO" in flags else
                     "VERIFIED_IN_MODEL" if all(x == "YES" for x in flags) else "UNKNOWN")
            yield dict(nodes=nodes, status=state, evidence=reasons)
            continue
        for start, end, flag, reason in edges:
            if start == nodes[-1] and end not in nodes:
                stack.append((nodes+[end], flags+[flag], reasons+[reason]))


def report(quote):
    return dict(observation=normalize(quote), routes=list(paths(EDGES)),
                realized_profit=None, withdrawable=0, decision="BLOCK_SETTLEMENT")


if __name__ == "__main__":
    import sys
    print(json.dumps(report(json.load(sys.stdin)), indent=2))
