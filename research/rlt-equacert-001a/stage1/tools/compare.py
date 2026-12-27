#!/usr/bin/env python3
"""Controls S01-S06, S09, N08, N09. usage: compare.py SUBJECT OUT_DIR

Loads both transcription programs, which share no code, and compares their output.
S05 here lists constructors only. Nothing in this file is a proof about all circuits.
"""
import importlib.util, itertools, json, random, sys
from pathlib import Path

subject, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
here = Path(__file__).resolve().parent


def load(n):
    sys.argv = [n, subject]
    sp = importlib.util.spec_from_file_location(n, here / f"{n}.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


A, L = load("transcribe_agda"), load("transcribe_lean")
res = {}


def record(i, ok, detail):
    res[i] = {"outcome": "PASS" if ok else "FAIL", "detail": detail}


W = lambda w: [list(x) for x in w]
gens = lambda n: [(g, d) for g, a in sorted(A.GEN.items()) for d in range(n - a + 1)]
bits = lambda n: list(itertools.product((False, True), repeat=n))
num = lambda s: sum(b << k for k, b in enumerate(s))


def fa(w, n, run=None):
    return [num((run or A.run)(w, s)) for s in sorted(bits(n), key=num)]


def fl(w, n, run=None):
    return [(run or L.run)(w, s) for s in range(1 << n)]


# S01
bad = [(n, g) for n in range(1, 5) for g in gens(n) if fa([g], n) != fl([g], n)]
record("S01", A.GEN == L.arity and not bad, {"placements": sum(len(gens(n)) for n in range(1, 5)), "differences": bad})


# S02, S03
def words(x, y):
    d = [k for k in sorted(set(x) | set(y)) if k not in x or k not in y or x[k]["wires"] != y[k]["wires"]
         or any(W(x[k][s]) != W(y[k][s]) for s in ("left", "right"))]
    return d


d = words(A.rules, L.rules)
record("S02", len(A.rules) == len(L.rules) == 7 and not d, {"sides": 14, "different": d})
d = words(A.laws, L.laws)
record("S03", len(A.laws) == len(L.laws) == 5 and not d, {"laws": sorted(A.laws), "different": d})

# S04
cnt, d = {}, {}
for n in range(1, 5):
    x = {(tuple(l), tuple(r)) for l, r in A.structural(n)}
    y = {(tuple(l), tuple(r)) for l, r in L.lifted(n)}
    cnt[n], d[n] = [len(x), len(y)], len(x ^ y)
record("S04", not any(d.values()), {"instances_agda_lean": cnt, "one_sided": d})

# S05
pb = (Path(subject) / "Agda/Presentation/Base.agda").read_text(encoding="utf-8")
pl = (Path(subject) / "Lean/QCert/Presentation.lean").read_text(encoding="utf-8")
ctors = [c for c in ("refl", "sym", "trans", "cong", "assoc", "left-unit", "right-unit", "axiom")
         if f"\n  {c} " in pb[pb.index("data _≈_"):pb.index("-- Lift propositional")]]
record("S05", len(ctors) == 8 and "Prop := conGen Γ w w'" in pl, {
    "agda_constructors": ctors, "lean": "conGen on FreeMonoid: least congruence, associativity and units built in",
    "needed_for_a_bridge": ["bracketed words modulo assoc and units are the free monoid",
                            "Mathlib's ConGen.Rel has refl, symm, trans, mul and of, matching the remaining constructors"],
    "formal_bridge": "NOT_ESTABLISHED"})

# S06
rng, bad, total = random.Random(20261227), [], 0
for n in range(1, 5):
    G = gens(n)
    for _ in range(10000):
        w = [rng.choice(G) for _ in range(rng.randrange(61))]
        total += 1
        if fa(w, n) != fl(w, n):
            bad.append((n, w))
record("S06", not bad, {"circuits": total, "differences": len(bad)})


# S09
def order(ps, m):
    """Schreier-Sims by stabiliser chain on m points."""
    idt = tuple(range(m)); mul = lambda p, q: tuple(q[i] for i in p)

    def inv(p):
        r = [0] * m
        for i, x in enumerate(p):
            r[x] = i
        return tuple(r)
    chain = []

    def sift(p, k=0):
        while k < len(chain):
            b, T, _ = chain[k]
            if p[b] not in T:
                return p, k
            p = mul(p, inv(T[p[b]])); k += 1
        return p, k

    def add(p, k):
        if p == idt:
            return
        if k == len(chain):
            b = next(i for i in range(m) if p[i] != i); chain.append([b, {b: idt}, []])
        b, T, S = chain[k]; S.append(p)
        todo = [(x, s) for x in list(T) for s in S]
        while todo:
            x, s = todo.pop(); q = mul(T[x], s); y = q[b]
            if y not in T:
                T[y] = q; todo += [(y, t) for t in S]
            else:
                r, j = sift(mul(q, inv(T[y])), k + 1)
                if r != idt:
                    add(r, k + 1) if j == k + 1 else insert(r, k + 1, j)

    def insert(r, lo, j):
        for k in range(lo, j + 1):
            add(r, k)
    for p in ps:
        r, j = sift(p)
        if r != idt:
            insert(r, 0, j)
    n = 1
    for _, T, _ in chain:
        n *= len(T)
    return n


def holds(M, f):
    return [k for k, r in {**M.rules, **M.laws}.items() if f(r["left"], r["wires"]) != f(r["right"], r["wires"])]


want = {1: 2, 2: 24, 3: 40320, 4: 10461394944000}
got = {n: order([tuple(fl([g], n)) for g in gens(n)], 1 << n) for n in want}
record("S09", not holds(A, fa) and not holds(L, fl) and got == want,
       {"false_rules": [holds(A, fa), holds(L, fl)], "orders": got, "registered": want})


# N08: CX with control and target exchanged on the Agda side
def runx(w, s):
    for g, d in w:
        t = s[d:]
        t = (t[0], t[0] != t[1], *t[2:]) if g == "CX" else A.gate(g, t)
        s = s[:d] + tuple(t)
    return s


s1 = [(n, g) for n in range(1, 5) for g in gens(n) if fa([g], n, runx) != fl([g], n)]
rng = random.Random(20261227); s6 = 0
for n in range(1, 5):
    G = gens(n)
    for _ in range(1000):
        w = [rng.choice(G) for _ in range(rng.randrange(61))]
        s6 += fa(w, n, runx) != fl(w, n)
record("N08", bool(s1) and s6 > 0, {"S01_differences": len(s1), "S06_differences_of_4000": s6})

# N09: every word of the Lean side reversed
R = {k: {"wires": r["wires"], "left": r["left"][::-1], "right": r["right"][::-1]} for k, r in L.rules.items()}
flag = words(A.rules, R)
sound = [k for k, r in R.items() if fl(r["left"], r["wires"]) != fl(r["right"], r["wires"])]
record("N09", flag == ["r2", "r4", "r7"] and not sound, {"flagged": flag, "unsound_after_reversal": sound})

(out / "correspondence.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
for k, v in res.items():
    print(k, v["outcome"], json.dumps(v["detail"], ensure_ascii=False)[:230])
sys.exit(any(v["outcome"] != "PASS" for v in res.values()))
