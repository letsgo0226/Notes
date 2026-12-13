"""Synthetic spot fills only. Fixed 0.0004 BTC lot and illustrative 10 bps per side.
Replay from genesis. No liquidity model, network, credentials or execution.
"""
from decimal import Decimal as D, localcontext
import json
import re
import engine

LOT = D("0.0004")
FEE = D("0.001")


def snapshots(rows):
    """Rows: venue, base, quote, UTC second, price string, explicit action."""
    state = engine.initial()
    source = None
    cost = None
    for venue, base, quote, tick, price, action in rows:
        if venue not in ("fixture-a", "fixture-b") or (base, quote) != ("BTC", "USDT"):
            raise ValueError("unsupported instrument")
        if source is not None and source != venue:
            raise ValueError("mixed venues")
        source = venue
        if type(price) is not str or not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,8})?", price) or D(price) <= 0:
            raise ValueError("invalid price")
        with localcontext() as ctx:
            ctx.prec = 50
            gross = D(price) * LOT
            pnl = amount = D(0)
            if action == "BUY" and cost is None:
                amount = gross
                cost = gross * (1 + FEE)
            elif action == "SELL" and cost is not None:
                amount = gross
                pnl = gross * (1 - FEE) - cost
                cost = None
            elif action != "HOLD":
                raise ValueError("invalid position transition")
            state = engine.step(state, tick, str(pnl), str(amount))
            record = dict(state, venue=venue, symbol="BTCUSDT", action=action,
                          price=price, open_cost=str(cost) if cost is not None else None)
            # G from the supplied kernel, scoped to one canonical record.
            n = 1
            for byte in json.dumps(record, sort_keys=True, separators=(",", ":")).encode():
                n = 257 * n + byte + 1
        yield record, hex(n)
