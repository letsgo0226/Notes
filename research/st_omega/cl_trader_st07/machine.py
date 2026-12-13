"""ST07 offline research controller; no execution adapters or policy mutation."""
from hashlib import sha256
import json
import re

VERSION = "cl-trader-st07.1"
AUTH = ("offline-fixtures", "public-docs", "read-research-source")
ZERO = "0" * 64
MAX_STEPS = 128
STATES = set("""INITIALIZE RESTORE DISCOVER READ ENCODE ENUMERATE SIMULATE
 EVALUATE REFLECT REPAIR VERIFY CERTIFY CHECKPOINT REPORT SUSPEND HALT""".split())
TABLE = {
    ("INITIALIZE", "TRUE"): "RESTORE",
    ("RESTORE", "VALID_CHECKPOINT"): "DISCOVER",
    ("RESTORE", "FIRST_RUN"): "DISCOVER",
    ("RESTORE", "CORRUPTED"): "SUSPEND",
    ("DISCOVER", "SOURCES_FOUND"): "READ",
    ("READ", "VERIFIED"): "ENCODE",
    ("ENCODE", "REVERSIBLE"): "ENUMERATE",
    ("ENUMERATE", "SAFE_CANDIDATE"): "SIMULATE",
    ("SIMULATE", "COMPLETED"): "EVALUATE",
    ("EVALUATE", "RESULT"): "REFLECT",
    ("REFLECT", "COUNTEREXAMPLE"): "REPAIR",
    ("REFLECT", "NO_KNOWN_DEFECT"): "VERIFY",
    ("REPAIR", "SAFE_REVISION"): "VERIFY",
    ("VERIFY", "PASS"): "CERTIFY",
    ("VERIFY", "FAIL"): "REPAIR",
    ("CERTIFY", "VALID"): "CHECKPOINT",
    ("CHECKPOINT", "SAVED"): "REPORT",
    ("REPORT", "CONTINUE"): "DISCOVER",
}
EVIDENCE_EVENTS = {"PASS", "VALID", "SAVED", "VALID_CHECKPOINT"}


def digest(x):
    return sha256(json.dumps(x, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def is_hash(x):
    return type(x) is str and re.fullmatch(r"[0-9a-f]{64}", x) is not None


def genesis(program, tape, budget):
    if not is_hash(program) or not is_hash(tape) or type(budget) is not int or not 0 <= budget <= MAX_STEPS:
        raise ValueError("invalid genesis")
    return dict(machine_version=VERSION, research_state="INITIALIZE",
                tape_digest=tape, program_digest=program, parent_digest=ZERO,
                verified_results=[], failed_tests=[], counterexamples=[],
                unresolved_questions=["INDEPENDENT_EXTERNAL_REVIEW"],
                authorization_scope=list(AUTH), next_transition=None,
                remaining=budget, sequence=0)


def next_state(state, event, remaining, reviewed=False):
    if state in {"HALT", "SUSPEND"}:
        return state
    if event in {"HUMAN_STOP", "SAFETY_VIOLATION"}:
        return "HALT"
    if event == "AUTHORIZATION_REQUIRED":
        return "SUSPEND"
    if remaining == 0 or event == "BUDGET_EXHAUSTED":
        return "CHECKPOINT" if state != "CHECKPOINT" else "SUSPEND"
    if event in EVIDENCE_EVENTS and reviewed is not True:
        return "SUSPEND"
    if event == "NO_SAFE_CANDIDATE" and state == "ENUMERATE":
        return "SUSPEND"
    if event == "UNKNOWN_ETHICS" and state == "ENUMERATE":
        return "SUSPEND"
    return TABLE.get((state, event), "SUSPEND")


def advance(prior, event, evidence=None, *, trusted_receipts=()):
    """Receipt pins come from independent caller, never from tape or next snapshot.

    Budget counts experimental steps, not the final two housekeeping writes.
    A simulated certificate is not independent adoption approval.
    """
    if type(event) is not str or not re.fullmatch("[A-Z_]{1,40}", event):
        raise ValueError("invalid event")
    if evidence is not None and not is_hash(evidence):
        raise ValueError("invalid evidence digest")
    if prior["research_state"] in {"HALT", "SUSPEND"}:
        raise ValueError("terminal research state")
    remaining = prior["remaining"]
    if event == "BUDGET_EXHAUSTED":
        remaining = 0
    receipt = digest([digest(prior), event, evidence])
    reviewed = evidence is not None and receipt in trusted_receipts
    state = next_state(prior["research_state"], event, remaining, reviewed)
    result = dict(prior, research_state=state, sequence=prior["sequence"]+1,
                  remaining=max(0, remaining-1), parent_digest=digest(prior),
                  next_transition=dict(event=event, evidence=evidence))
    if remaining == 0 and state == "CHECKPOINT":
        result["unresolved_questions"] = prior["unresolved_questions"] + ["BUDGET_EXHAUSTED"]
    if state == "CERTIFY" and event == "PASS" and reviewed:
        result["verified_results"] = prior["verified_results"] + [evidence]
    if event == "FAIL" and prior["research_state"] == "VERIFY" and evidence is not None:
        result["failed_tests"] = prior["failed_tests"] + [evidence]
    if event == "COUNTEREXAMPLE" and prior["research_state"] == "REFLECT" and evidence is not None:
        result["counterexamples"] = prior["counterexamples"] + [evidence]
    if prior["research_state"] == "ENUMERATE" and event in {"UNKNOWN_ETHICS", "NO_SAFE_CANDIDATE"}:
        result["unresolved_questions"] = prior["unresolved_questions"] + [
            "ABSTAIN" if event == "UNKNOWN_ETHICS" else "HOLD_CASH"]
    return result


def restore_chain(chain, *, genesis_pin, head_pin, trusted_receipts=()):
    """Validate against externally retained pins; never rewrite the input."""
    if type(chain) is not list or not 1 <= len(chain) <= MAX_STEPS+3:
        raise ValueError("invalid chain length")
    root = chain[0]
    if (not is_hash(genesis_pin) or not is_hash(head_pin) or
        digest(root) != genesis_pin or digest(chain[-1]) != head_pin or
        digest(root) != digest(genesis(root["program_digest"], root["tape_digest"], root["remaining"]))):
        raise ValueError("invalid root or head anchor")
    for a, b in zip(chain, chain[1:]):
        info = b["next_transition"]
        expected = advance(a, info["event"], info["evidence"], trusted_receipts=trusted_receipts)
        if digest(expected) != digest(b):
            raise ValueError("invalid transition, policy or authorization")
    return chain[-1]
