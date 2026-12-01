"""Research only: caller supplies trusted key and independently retained anchor.
No network, real credentials, or broker operations. No durable anchor service.
"""
import hashlib, hmac, json
from engine import step

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def seal(state, sequence, previous, key):
    if type(sequence) is not int or sequence < 1 or len(key) < 32:
        raise ValueError("invalid envelope parameters")
    body = dict(version=1, sequence=sequence, previous=previous, state=state)
    return dict(body=body, mac=hmac.new(key,canonical(body),hashlib.sha256).hexdigest())

def digest(envelope):
    return hashlib.sha256(canonical(envelope)).hexdigest()

def accept(envelope, anchor, key):
    if len(key) < 32:
        raise ValueError("invalid key")
    body = envelope["body"]
    mac = hmac.new(key,canonical(body),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(mac,envelope["mac"]):
        raise ValueError("authentication failed")
    if body["version"] != 1 or type(body["sequence"]) is not int or body["sequence"] != anchor["sequence"]+1 or body["previous"] != anchor["digest"]:
        raise ValueError("rollback, gap or fork")
    state = body["state"]
    if state.get("live_armed") is not False or state.get("dry_run") is not True or state.get("kill_switch") is not True:
        raise ValueError("unsafe flags")
    if state["tick"] <= anchor["state"]["tick"]:
        raise ValueError("nonmonotonic tick")
    # Recompute permitted transition from the trusted prior state.
    from decimal import Decimal
    prior = anchor["state"]
    old = Decimal(prior["pnl"]) if state["tick"]//86400 == prior["day"] else Decimal(0)
    expected = step(prior,state["tick"],str(Decimal(state["pnl"])-old))
    if expected != state:
        raise ValueError("invalid state transition")
    return dict(sequence=body["sequence"],digest=digest(envelope),state=state)
