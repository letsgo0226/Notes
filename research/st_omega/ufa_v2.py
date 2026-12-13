"""Offline TW evidence graph. No credentials, network, or payment transport."""
from dataclasses import dataclass
import json
from ufa_v1 import SOURCE, TARGET

# Node identity includes provider, asset and rail. No implicit conversion.
@dataclass(frozen=True)
class Leg:
    src: str
    dst: str
    evidence: str
    status: str = "UNKNOWN"
    owner: bool | None = None
    api: bool | None = None

    def verdict(self):
        if self.status == "NO" or self.owner is False or self.api is False:
            return "UNSUPPORTED"
        if self.status == "UNLISTED":
            return "UNLISTED"
        if (self.status == "YES" and self.owner is True and self.api is True
                and self.evidence.strip()):
            return "MODEL_ONLY"
        return "UNKNOWN"


W = "wallet:USDT:network-unverified"
BANK = "TW:bank:fiat"
LEGS = (
    Leg(SOURCE,TARGET,"Direct payout unverified"),
    Leg(SOURCE,BANK,"Fiat conversion and bank eligibility unknown"),
    Leg(BANK,TARGET,"PayPal TW HELP114","NO"),
    Leg(SOURCE,W,"Network and same-owner withdrawal unverified"),
    Leg(W,TARGET,"Matching deposit rail unverified"),
    Leg(W,"MoonPay:sale","Asset, network and seller eligibility unknown"),
    Leg("MoonPay:sale",TARGET,"MoonPay 384613 rest of world","NO"),
    Leg(W,"Coinbase:USDT","Network and account eligibility unknown"),
    Leg("Coinbase:USDT","Coinbase:fiat","Conversion unverified"),
    Leg("Coinbase:fiat",TARGET,"Coinbase PayPal FAQ TW absent","UNLISTED"),
    Leg("Coinbase:fiat",BANK,"Bank payout unverified"),
    Leg("MoonPay:sale",BANK,"Bank payout unverified"),
    Leg("PayPal:funded_sender",TARGET,"Separate funding source"),
)


def assess(legs=LEGS):
    priority = ("UNSUPPORTED","UNLISTED","UNKNOWN","MODEL_ONLY")
    pending = [([SOURCE], [])]
    routes = []
    while pending:
        nodes, trail = pending.pop()
        if nodes[-1] == TARGET:
            labels = [edge.verdict() for edge in trail]
            routes.append(dict(path=nodes, status=min(labels,key=priority.index),
                               checks=list(zip(labels,[e.evidence for e in trail]))))
            continue
        for edge in legs:
            if edge.src == nodes[-1] and edge.dst not in nodes:
                pending.append((nodes+[edge.dst],trail+[edge]))
    return dict(routes=routes, decision="BLOCK_SETTLEMENT", withdrawable=0)


if __name__ == "__main__":
    print(json.dumps(assess(),indent=2))
