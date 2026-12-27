#!/usr/bin/env python3
"""Transcription L: reads the Lean source only. usage: transcribe_lean.py SUBJECT OUT.json

Terms are parsed from Theory.lean and Lib/CircuitProp.lean by turning them into Python
expressions over a small word class. Gate meanings are written by hand from semG in
Semantics.lean; here a state is an integer whose bit k is wire k (the file's `num`).
"""
import json, re, sys
from pathlib import Path

base = Path(sys.argv[1]) / "Lean/QCert/Alt16RevCir"
TH = (base / "Theory.lean").read_text(encoding="utf-8")
CP = (base / "Lib/CircuitProp.lean").read_text(encoding="utf-8")
SY = (base / "Syntactics.lean").read_text(encoding="utf-8")


class W(tuple):
    def __mul__(self, o):
        return W(tuple(self) + tuple(o))


def shift(w):
    return W((g, d + 1) for g, d in w)


ONE = W()
env = {"shift": shift, "ONE": ONE}
arity = {}
for nm, n, k in re.findall(r"abbrev (\w+) : Circ \(n \+ (\d)\) := g(\d) Gate\.\1_gate", SY):
    assert n == k
    arity[nm] = int(k)
    env[nm] = W([(nm, 0)])
assert sorted(arity) == ["CCX", "CX", "Ex", "X"]
assert "instance : HasSwap Gate := ⟨Gate.Ex_gate⟩" in SY
env["σ"] = env["Ex"]


def ev(term, extra=None):
    t = term.strip().replace("CCX₃₂₀", "CCX320")
    t = re.sub(r"shift (\w+)", r"shift(\1)", t)
    while re.search(r"shift \(", t):
        t = re.sub(r"shift \(", "shift(", t)
    t = re.sub(r"(?<![\w(])1(?![\w)])", "ONE", " " + t + " ").strip()
    return eval(t, {"__builtins__": {}}, {**env, **(extra or {})})


for nm in ("CXd", "CCXd", "CCX₃₂₀"):
    m = re.search(rf"abbrev {nm} : Circ \(n \+ \d\) := (.+)", TH)
    env[nm.replace("₃₂₀", "320")] = ev(m.group(1))


def args(s):
    """Split 'A B' where each argument is a parenthesised term or a single token."""
    out, i = [], 0
    while i < len(s):
        if s[i] == " ":
            i += 1
        elif s[i] == "(":
            d, j = 1, i + 1
            while d:
                d += {"(": 1, ")": -1}.get(s[j], 0); j += 1
            out.append(s[i + 1:j - 1]); i = j
        else:
            j = i
            while j < len(s) and s[j] != " ":
                j += 1
            out.append(s[i:j]); i = j
    return out


rules = {}
for nm, n, rest in re.findall(r"(?m)^  \| (r\d) : TRel (\d) (.+)$", TH):
    a, b = args(rest)
    rules[nm] = {"wires": int(n), "left": ev(a), "right": ev(b)}

# σc 0 = 1, σc 1 = σ, σc (k+2) = shift (σc (k+1)) * σ
assert re.search(r"\| 0, _ => 1\n  \| 1, _ => σ\n  \| k \+ 2, _ => shift \(σc \(k \+ 1\)\) \* σ", CP)
C = {0: ONE, 1: env["σ"]}
C[2] = shift(C[1]) * env["σ"]
C[3] = shift(C[2]) * env["σ"]
laws = {}
m = re.search(r"\| σ_inv \{n : ℕ\} : Sym \(n \+ (\d)\) \((.+?)\) 1", CP)
laws["inv"] = {"wires": int(m.group(1)), "left": ev(m.group(2)), "right": ONE}
for nm, k in arity.items():
    m = re.search(rf"\| σ_nat{'₀₁₂₃'[k]} \{{n : ℕ\}} \(h : Gate {k}\) : Sym \(n \+ (\d)\) (.+)", CP)
    a, b = args(m.group(2))
    f = lambda s: re.sub(r"\(H\)", "H", s.replace(f"g{k} h", "H")).replace(f"σc {k}", "SC")
    x = {"H": env[nm], "SC": C[k]}
    laws["nat " + nm] = {"wires": int(m.group(1)), "left": ev(f(a), x), "right": ev(f(b), x)}


BA = (Path(sys.argv[1]) / "Lean/QCert/Circuit/Basic.lean").read_text(encoding="utf-8")
for k in (1, 2, 3):
    u = ".up" * k
    assert f"| comm{k} {{n : ℕ}} (h : Gate {k}) (g : Gen Gate n) :\n      Lift R (n + {k}) (FreeMonoid.of g{u} * g{k} h) (g{k} h * FreeMonoid.of g{u})" in BA, k
assert "Lift R n w v → Lift R (n + 1) (Circuit.shift w) (Circuit.shift v)" in BA


def lifted(n):
    """Lift (PropRel TRel) n, built by recursion on the width through the constructor `shift`."""
    if n == 0:
        return set()
    s = {(shift(a), shift(b)) for a, b in lifted(n - 1)}
    for r in list(rules.values()):
        if r["wires"] == n:
            s.add((r["left"], r["right"]))
    for r in laws.values():
        if r["wires"] <= n:
            s.add((r["left"], r["right"]))
    for h, k in arity.items():
        for g, a in arity.items():
            for d in range(n - k - a + 1):
                x, y = W([(g, d + k)]), W([(h, 0)])
                s.add((x * y, y * x))
    return s


def gate(g, d, s):                    # Semantics.lean, semG and Gen.up
    b = lambda k: s >> (d + k) & 1
    if g == "X":
        return s ^ (1 << d)
    if g == "CX":
        return s ^ (b(1) << d)
    if g == "Ex":
        return s ^ ((b(0) ^ b(1)) * (3 << d))
    return s ^ ((b(1) & b(2)) << d)


def run(w, s):                        # sem (w * v) x = sem v (sem w x)
    for g, d in w:
        s = gate(g, d, s)
    return s


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(
        {"source": "lean", "arity": arity, "rules": rules, "laws": laws,
         "instances": {n: sorted(lifted(n)) for n in (1, 2, 3, 4)}}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
