#!/usr/bin/env python3
"""Transcription A: reads the Agda source only. usage: transcribe_agda.py SUBJECT OUT.json

Rules, abbreviations, swap laws and the definition of the cycles sigma are read from the text of
Theory.agda and Circuit/Prop.agda. Gate meanings are written by hand from Semantics.agda, lines
"The gates": the state is a vector with wire 0 first, and a word runs left to right.
"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1])
F = root / "Agda/Examples/Groups/Alt16-RevCir"
theory = (F / "Theory.agda").read_text(encoding="utf-8")
prop = (root / "Agda/Circuit/Prop.agda").read_text(encoding="utf-8")
synt = (F / "Syntactics.agda").read_text(encoding="utf-8")

# one-letter circuits: X = [ X-gen ], pattern X-gen = gate₁ X-gate
GEN = {}
for g, k in re.findall(r"pattern (\w+)-gen\s*= gate([₁₂₃])", synt):
    assert re.search(rf"(?m)^{g} = \[ {g}-gen \]ʷ$", synt), g
    GEN[g] = "₀₁₂₃".index(k)
assert set(GEN) == {"X", "CX", "Ex", "CCX"}
DEF = {}


def word(s, env=None):
    """Agda term with • (associative here), ε, names, ↑ and parentheses -> list of (gate, offset)."""
    toks = re.findall(r"σ⁻?\[ \w+ \]|[()•↑ε]|[^\s()•↑]+", s)
    pos = 0

    def atom():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t == "(":
            r = expr(); assert toks[pos] == ")"; pos += 1
        elif t == "ε":
            r = []
        elif env and t in env:
            r = env[t]
        elif t in GEN:
            r = [(t, 0)]
        else:
            r = DEF[t]
        while pos < len(toks) and toks[pos] == "↑":
            pos += 1; r = [(g, d + 1) for g, d in r]
        return r

    def expr():
        nonlocal pos
        r = atom()
        while pos < len(toks) and toks[pos] == "•":
            pos += 1; r = r + atom()
        return r

    r = expr(); assert pos == len(toks), s
    return r


for name in ("CX↓", "CCX↓", "CCX₃₂₀"):
    DEF[name] = word(re.search(rf"(?m)^{name} = (.+)$", theory).group(1))

rules = {}
block = theory[theory.index("data _TRel,_===_"):theory.index("-- With the swap rules")]
for name, n, l, r in re.findall(r"(?m)^  (r\d) : (\d) TRel, (.+?)\s+=== (.+)$", block):
    rules[name] = {"wires": int(n), "left": word(l), "right": word(r)}

# σ is the letter of Ex-gate; the module is opened as  Circuit.Prop Gate Ex-gate
assert "open import Circuit.Prop Gate Ex-gate public" in synt
SIG = {"σ[ 0 ]": [], "σ[ 1 ]": [("Ex", 0)]}
assert re.search(r"σ\[ 0 \]\s+= ε\nσ\[ 1 \]\s+= σ\nσ\[ ₂₊ k \] = σ\[ ₁₊ k \] ↑ • σ", prop)
for k in (2, 3):
    SIG[f"σ[ {k} ]"] = [(g, d + 1) for g, d in SIG[f"σ[ {k-1} ]"]] + [("Ex", 0)]
laws = {}
assert re.search(r"σ-inv\s+: \(₂₊ n\) Sym, σ • σ === ε", prop)
laws["inv"] = {"wires": 2, "left": [("Ex", 0)] * 2, "right": []}
for g, a in GEN.items():
    m = re.search(rf"σ-nat{'₀₁₂₃'[a]} : \(h : Gate {a}\) → \((.)₊ n\) Sym,\s+(.+?) === (.+)\n", prop)
    n = "₀₁₂₃₄".index(m.group(1)); assert n == a + 1
    env = {**SIG, "[h]": [(g, 0)]}
    sub = lambda s: s.replace(f"[ gate{'₀₁₂₃'[a]} h ]ʷ", "[h]")
    laws["nat " + g] = {"wires": n, "left": word(sub(m.group(2)), env), "right": word(sub(m.group(3)), env)}


base = (root / "Agda/Circuit/Base.agda").read_text(encoding="utf-8")
sub1 = "₀₁₂₃"
for k in (1, 2, 3):
    u = "↥ " * k
    assert re.search(rf"comm{sub1[k]} : \(h : Gate {k}\) \(g : Gen n\) → \({sub1[k]}₊ n\) VRel,\s+"
                     rf"\[ g {u}\]ʷ • \[ gate{sub1[k]} h \]ʷ === \[ gate{sub1[k]} h \]ʷ • \[ g {u}\]ʷ", base), k
assert re.search(r"cong↑ : n VRel, w === v → \(₁₊ n\) VRel, w ↑ === v ↑", base)


def structural(n):
    """Instances on n wires: commutations, then every rule and law moved up by cong↑."""
    gens = lambda m: [(g, d) for g, a in GEN.items() for d in range(m - a + 1)]
    out = set()
    for m in range(1, n + 1):
        here = [([(g, d + a), (h, 0)], [(h, 0), (g, d + a)]) for h, a in GEN.items() if a <= m for g, d in gens(m - a)]
        here += [(r["left"], r["right"]) for r in rules.values() if r["wires"] == m]
        here += [(r["left"], r["right"]) for r in laws.values() if r["wires"] <= m]
        up = lambda w: tuple((g, d + n - m) for g, d in w)
        out |= {(up(l), up(r)) for l, r in here}
    return sorted(out)


def gate(g, s):                       # Semantics.agda, ⟦_⟧ᵍ
    if g == "X":
        a, *x = s; return (not a, *x)
    if g == "CX":
        a, b, *x = s; return (a != b, b, *x)
    if g == "Ex":
        a, b, *x = s; return (b, a, *x)
    a, b, c, *x = s; return (a != (b and c), b, c, *x)


def run(w, s):                        # ⟦ w • v ⟧ applies ⟦ w ⟧ first
    for g, d in w:
        s = s[:d] + gate(g, s[d:])
    return s


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(
        {"source": "agda", "arity": GEN, "rules": rules, "laws": laws,
         "instances": {n: structural(n) for n in (1, 2, 3, 4)}}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
