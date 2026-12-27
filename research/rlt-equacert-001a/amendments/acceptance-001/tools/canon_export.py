#!/usr/bin/env python3
"""Digest a lean4export 3.1.0 file declaration by declaration, whatever the record order.

usage: canon_export.py EXPORT OUT.tsv

Every name, level, expression and declaration is hashed over its content, with table indices
resolved. OUT.tsv has one line per native record: name, kind, full digest, core digest.
The full digest covers all fields. The core digest leaves out binder names, binder styles,
reducibility hints and the letE nondep flag, none of which decides typing.
Prints counts and the digest of the sorted table. It compares files; it proves nothing.
"""
import collections, hashlib, json, sys


def h(*xs):
    return hashlib.sha256(json.dumps(xs, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()[:40]


N, L, X, rows, meta = {0: ""}, {0: "z"}, {}, [], None
count = collections.Counter()


def names(v):
    return [N[i] for i in v]


def decl(d, full):
    """Resolve the indices of a declaration; expression fields become digests."""
    out = {}
    for k, v in d.items():
        if k in ("name", "induct", "ctor"):
            out[k] = N[v]
        elif k in ("all", "levelParams"):
            out[k] = names(v)
        elif k == "ctors" and v and not isinstance(v[0], dict):
            out[k] = names(v)
        elif k in ("type", "value", "rhs"):
            out[k] = X[v][0 if full else 1]
        elif k in ("ctors", "recs", "rules", "types"):
            out[k] = [decl(x, full) for x in v]
        elif k == "hints" and not full:
            continue
        else:
            assert isinstance(v, (int, str, bool)) or k == "hints", (k, v)
            out[k] = v
    return sorted(out.items())


for line in open(sys.argv[1], encoding="utf-8"):
    d = json.loads(line)
    if "in" in d:
        i = d.pop("in"); (k, v), = d.items()
        p = N[v["pre"]]; s = v["str"] if k == "str" else str(v["i"])
        N[i] = f"{p}.{s}" if p else s
        if k == "num":
            N[i] = N[i] + "\u2009"  # keeps the number 1 apart from the string "1"
    elif "il" in d:
        i = d.pop("il"); (k, v), = d.items()
        L[i] = h(k, N[v] if k == "param" else L[v] if k == "succ" else [L[x] for x in v])
    elif "ie" in d:
        i = d.pop("ie"); (k, v), = d.items()
        if k in ("bvar", "natVal", "strVal"):
            r = (h(k, v),) * 2
        elif k == "sort":
            r = (h(k, L[v]),) * 2
        elif k == "const":
            r = (h(k, N[v["name"]], [L[x] for x in v["us"]]),) * 2
        elif k == "app":
            r = tuple(h(k, X[v["fn"]][j], X[v["arg"]][j]) for j in (0, 1))
        elif k in ("lam", "forallE"):
            r = tuple(h(k, X[v["type"]][j], X[v["body"]][j], *([N[v["name"]], v["binderInfo"]] if j == 0 else [])) for j in (0, 1))
        elif k == "letE":
            r = tuple(h(k, X[v["type"]][j], X[v["value"]][j], X[v["body"]][j], *([N[v["name"]], v["nondep"]] if j == 0 else [])) for j in (0, 1))
        elif k == "proj":
            r = tuple(h(k, N[v["typeName"]], v["idx"], X[v["struct"]][j]) for j in (0, 1))
        else:
            raise SystemExit(f"unknown expression record {k}")
        X[i] = r
    elif "meta" in d:
        meta = d["meta"]
    else:
        (k, v), = d.items(); count[k] += 1
        if k == "inductive":
            name = N[v["types"][0]["name"]]
            for f in ("types", "ctors", "recs"):
                count[f"{f} inside inductive records"] += len(v[f])
        else:
            name = N[v["name"]]
        rows.append((name, k, h(k, decl(v, True)), h(k, decl(v, False))))

rows.sort()
text = "".join("\t".join(r) + "\n" for r in rows)
open(sys.argv[2], "w", encoding="utf-8").write(text)
col = lambda j: hashlib.sha256("".join("\t".join((r[0], r[1], r[j])) + "\n" for r in rows).encode()).hexdigest()
print(json.dumps({"meta": meta, "native_records": len(rows), "counts": dict(sorted(count.items())),
                  "full": col(2), "core": col(3)}, indent=1))
