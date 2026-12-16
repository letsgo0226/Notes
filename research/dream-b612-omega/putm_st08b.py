"""Finite-table binary arithmetic. Little-endian, unsigned bit strings."""
import json
import re
import sys
from functools import lru_cache

L, R, BLANK = -1, -2, -3
A, B, Q, D, F, T = range(6)
COLS = range(64)
HALT, NEG, ZERO = "ok", "negative", "division_by_zero"
PROGRAMS = {
    "add": [("+", A, B, Q), ("go", HALT)],
    "sub": [("-", A, B, Q, HALT, NEG)],
    "mul": [("?", B, 7, 1), ("b", B, 3, 2), ("+", Q, A, Q),
            ("l", A), ("r", B), ("go", 0), ("go", HALT), ("go", HALT)],
    "div": [("?", B, ZERO, 1), ("copy", B, D), ("one", F),
            ("-", A, D, T, 4, 7), ("l", D), ("l", F), ("go", 3),
            ("r", D), ("r", F), ("?", F, HALT, 11), ("go", NEG),
            ("-", A, D, T, 12, 7), ("copy", T, A), ("+", Q, F, Q),
            ("go", 7)],
}


def bit(symbol, track):
    return symbol >> track & 1


@lru_cache(None)
def table(op):
    code = PROGRAMS["div" if op in ("div", "mod") else op]
    rules = {}
    def entry(i): return i, ("seek" if type(i) is int and code[i][0] == "r" else 0)
    for i, (kind, *args) in enumerate(code):
        for f in range(2):
            q = (i, f)
            if kind == "go":
                for u in (*COLS, L, R):
                    rules[q, u] = (entry(args[0]), u, 0)
                continue
            if kind == "r":
                rules[q, L] = (entry(i + 1), L, 1)
                rules[(i, "seek"), L] = ((i, "seek"), L, 1)
                rules[(i, "seek"), R] = ((i, 0), R, -1)
                for u in COLS:
                    rules[(i, "seek"), u] = ((i, "seek"), u, 1)
                    j, = args
                    rules[q, u] = ((i, bit(u, j)), (u & ~(1 << j)) | f << j, -1)
                continue
            if kind == "-": nxt = args[3 + f]
            elif kind in ("?", "b"): nxt = args[1 + f]
            else: nxt = i + 1
            rules[q, R] = (("rew", nxt), R, -1)
            for u in COLS:
                v, c = u, f
                if kind in ("+", "-"):
                    a, b, j = args[:3]
                    s = bit(u, a) + (bit(u, b) + f) * (1 if kind == "+" else -1)
                    v = (u & ~(1 << j)) | (s & 1) << j
                    c = int(s >= 2 if kind == "+" else s < 0)
                elif kind in ("copy", "one", "l"):
                    j = args[-1]
                    x = bit(u, args[0]) if kind == "copy" else (1 - f if kind == "one" else f)
                    v = (u & ~(1 << j)) | x << j
                    c = int(kind == "one" or (kind == "l" and bit(u, j)))
                elif kind in ("?", "b"):
                    c = (f | bit(u, args[0])) if kind == "?" else (bit(u, args[0]) if f == 0 else f)
                rules[q, u] = ((i, c), v, 1)
        # Read exactly the low bit (not any set bit).
        if kind == "b":
            a, zero, one = args
            for u in COLS: rules[(i, 0), u] = (("rew", one if bit(u, a) else zero), u, -1)
        for u in COLS: rules[("rew", i), u] = (("rew", i), u, -1)
        rules[("rew", i), L] = ((i, "seek" if kind == "r" else 0), L, 1)
    for status in (HALT, NEG, ZERO):
        for u in COLS: rules[("rew", status), u] = (("rew", status), u, -1)
        rules[("rew", status), L] = ((status, 0), L, 1)
    return rules


def run(rules, tape, q, head, budget, blank=BLANK):
    for t in range(budget + 1):
        key = q, tape.get(head, blank)
        if key not in rules: return "halted", t, q, head, tape
        if t == budget: return "limit", t, q, head, tape
        q, v, move = rules[key]
        if v == blank: tape.pop(head, None)
        else: tape[head] = v
        head += move


def arithmetic(op, a, b, budget=None):
    if op not in (*PROGRAMS, "mod") or not all(
            type(x) is str and re.fullmatch(r"[01]+", x) for x in (a, b)):
        raise ValueError("expected op and two unsigned binary strings")
    width = 2 * max(len(a), len(b)) + 2
    tape = {-1: L, width: R}
    tape.update({i: (ord(x)-48) | ((ord(y)-48) << B)
                 for i, (x, y) in enumerate(zip(a.zfill(width)[::-1], b.zfill(width)[::-1]))})
    status, steps, q, _, t = run(table(op), tape, (0, 0), 0,
                                 budget if budget is not None else 64*(width+2)**2)
    out = {"status": q[0] if status == "halted" else status, "steps": steps}
    if q[0] == HALT:
        def read(k): return "".join(str(bit(t[i], k)) for i in reversed(range(width))).lstrip("0") or "0"
        out["value"] = read(A if op == "mod" else Q)
        if op == "div": out["remainder"] = read(A)
    return out


if __name__ == "__main__":
    print(json.dumps(arithmetic(*sys.argv[1:])))
