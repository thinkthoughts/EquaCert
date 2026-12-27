#!/usr/bin/env python3
"""Judge an X01 run by the rules of AMENDMENT-002. usage: x01_evaluate.py OUT BASE HERE"""
import collections, gzip, json, sys
from pathlib import Path
O, B, H = map(Path, sys.argv[1:])
M = "QCert.Alt16RevCir.MainTheorem."
TARGETS = [M + t for t in ("soundR", "completeR", "presentationR", "complete₁", "complete₂", "complete₃", "presentation₁", "presentation₂", "presentation₃")]
R, notes = {}, []
put = lambda i, ok, d: R.__setitem__(i, {"outcome": ok if isinstance(ok, str) else "PASS" if ok else "FAIL", "detail": d})
steps = {l.split()[0]: int(l.split()[1]) for l in (O / "ev/steps.txt").read_text().splitlines()}


def table(f):
    op = gzip.open if str(f).endswith(".gz") else open
    return {r[0]: r for r in (l.rstrip("\n").split("\t") for l in op(f, "rt", encoding="utf-8"))}


def exported(f):
    """Names and kinds in an export, read straight from its records."""
    N, out = {0: ""}, []
    for l in open(f, encoding="utf-8"):
        d = json.loads(l)
        if "in" in d:
            k = "str" if "str" in d else "num"; v = d[k]; p = N[v["pre"]]; s = v["str"] if k == "str" else str(v["i"])
            N[d["in"]] = f"{p}.{s}" if p else s
        elif not ({"il", "ie", "meta"} & set(d)):
            (k, v), = d.items()
            if k == "inductive":
                out += [(N[x["name"]], kind) for f2, kind in (("types", "inductive"), ("ctors", "ctor"), ("recs", "recursor")) for x in v[f2]]
            else:
                out.append((N[v["name"]], k))
    return out


same = (O / "ev/base-before.sha256").read_text() == (O / "ev/base-after.sha256").read_text()
put("E1", same, "every base evidence file unchanged" if same else "a base evidence file was changed, added or removed")
stopped = [s for s, c in steps.items() if c in (124, 137, 139)]; failed = [s for s, c in steps.items() if c and s not in stopped]
if stopped:
    put("X01", "BLOCKED", f"stopped by a resource limit: {stopped}")
elif failed:
    put("X01", "FAIL", f"steps failed: {failed}")
else:
    ex = exported(O / "x01.export"); rows = [json.loads(l) for l in open(O / "ev/nanoda.jsonl", encoding="utf-8")]
    na = [(r["name"], r["kind"]) for r in rows]; v = {r["name"]: r for r in rows}; c = collections.Counter(k for _, k in ex)
    put("I1", collections.Counter(ex) == collections.Counter(na) and len(v) == len(rows), f"{len(rows)} reported, {len(ex)} in the export: {dict(sorted(c.items()))}")
    base, new = table(B / "ev/inventory.tsv"), table(O / "ev/inventory.tsv")
    bad = sorted(n for n in base if n not in new or base[n][1:] != new[n][1:])
    put("I2", not bad, f"{len(base)} base records found with equal content" if not bad else f"{len(bad)} differ, first {bad[:3]}")
    bx = set(exported(B / "ev/rev.export")); added = sorted(set(ex) - bx); ac = collections.Counter(k for _, k in added)
    (O / "ev/added.tsv").write_text("".join(f"{n}\t{k}\n" for n, k in added), encoding="utf-8")
    put("I3", len(bx) + len(added) == len(ex) and len(base) + sum(ac[k] for k in ac if k not in ("ctor", "recursor")) == len(new),
        f"{len(bx)} base + {len(added)} added = {len(ex)}; added {dict(sorted(ac.items()))}")
    miss = [t for t in TARGETS if v.get(t, {}).get("verdict") != "verified" or v[t]["kind"] != "thm"]
    put("I4", not miss, "nine targets verified" if not miss else f"not verified: {miss}")
    ax = sorted(n for n, k in ex if k == "axiom"); put("I5", set(ax) <= {"propext", "Classical.choice", "Quot.sound"}, f"axioms {ax}")
    canon = json.loads((O / "ev/canon.json").read_text()); ref = H / "reference/x01-reference.json"
    if ref.exists():
        r = json.loads(ref.read_text()); s = "SAME_DECLARATIONS" if canon["full"] == r["full"] else "SAME_UP_TO_BINDERS" if canon["core"] == r["core"] else "DIFFERENT"
        put("I6", "PASS" if s != "DIFFERENT" else "HELD", s)
        if s == "DIFFERENT":
            rt = table(H / "reference/x01-inventory.tsv.gz")
            (O / "ev/reference-difference.json").write_text(json.dumps({"only_reference": sorted(set(rt) - set(new)), "only_here": sorted(set(new) - set(rt)), "changed": sorted(n for n in set(rt) & set(new) if rt[n][3] != new[n][3])}, indent=1, ensure_ascii=False), encoding="utf-8")
    else:
        put("I6", "NOT_RUN", "no developer inventory yet; this run supplies it")
    nv = [r["name"] for r in rows if r["verdict"] != "verified"]
    ok = not nv and all(R[i]["outcome"] == "PASS" for i in ("E1", "I1", "I2", "I3", "I4", "I5"))
    put("X01", "HELD" if ok and R["I6"]["outcome"] == "HELD" else ok, f"{len(rows) - len(nv)} of {len(rows)} declarations verified")
if not same:
    put("X01", "FAIL", "base evidence was not preserved")
json.dump({"study": "RLT-EQUACERT-001A", "control": "X01", "supplementary": True, "outcomes": R}, open(O / "results.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
(O / "RESULT.md").write_text("# RLT-EQUACERT-001A · X01\n\nSupplementary; the Stage 1 verdict is separate.\n\n| Check | Outcome | Detail |\n| --- | --- | --- |\n" + "".join(f"| {i} | {r['outcome']} | {r['detail']} |\n" for i, r in sorted(R.items())), encoding="utf-8")
for i, r in sorted(R.items()):
    print(f"{i:4} {r['outcome']:8} {r['detail']}")
sys.exit(R["X01"]["outcome"] != "PASS")
