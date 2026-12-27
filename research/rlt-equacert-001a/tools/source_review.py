#!/usr/bin/env python3
"""Phase 0 static source review. Reads files only: runs no Agda, Lean or upstream script.

usage: python3 -I source_review.py FORK_CHECKOUT EXTRACTED_ARCHIVE OUT.json

Import closures are read from import lines, so they are a reading aid, not a
compiler's dependency list. "comment_or_layout" uses a small comment stripper;
it is a heuristic and never a proof that two files elaborate alike.
"""
import hashlib, json, os, re, sys

fork, arch, out = sys.argv[1:4]
ROOTS = {
    "reversible_agda": ("agda", "Examples.Groups.Alt16-RevCir.MainTheorem"),
    "reversible_lean": ("lean", "QCert.Alt16RevCir.MainTheorem"),
    "qudit_agda": ("agda", "Examples.Groups.Clifford+MinusOne.Qupit.MainTheorem"),
    "qudit_lean": ("lean", "QCert.QuditClifford.Theorem"),
}
BASE = {"agda": ("Agda", "", ".agda", r"(?m)^\s*(?:open\s+)?import\s+(\S+)"),
        "lean": ("Lean", "Lean", ".lean", r"(?m)^(?:public )?import (\S+)")}


def read(p):
    with open(p, "rb") as h:
        return h.read()


def strip(s, lang):
    op, cl = ("{-", "-}") if lang == "agda" else ("/-", "-/")
    res, i, d = [], 0, 0
    while i < len(s):
        if lang == "agda" and d == 0 and s.startswith("{-#", i):
            j = s.find("#-}", i)
            res.append(s[i:j + 3]); i = j + 3
        elif s.startswith(op, i):
            d += 1; i += 2
        elif d and s.startswith(cl, i):
            d -= 1; i += 2
        elif d:
            i += 1
        elif s.startswith("--", i) and (lang == "lean" or (
                (i == 0 or s[i - 1] in " \n\t(){};") and re.match(r"-+(\s|$|\w)", s[i:i + 90]))):
            j = s.find("\n", i)
            i = len(s) if j < 0 else j
        else:
            res.append(s[i]); i += 1
    return " ".join("".join(res).split())


def closure(lang, root):
    d, _, ext, pat = BASE[lang]
    seen, outside, todo = {}, set(), [root]
    while todo:
        m = todo.pop()
        if m in seen or m in outside:
            continue
        p = os.path.join(fork, d, m.replace(".", "/") + ext)
        if not os.path.isfile(p):
            outside.add(m); continue
        b = read(p)
        seen[m] = hashlib.sha256(b).hexdigest()
        todo += re.findall(pat, b.decode("utf-8"))
    return seen, outside


def compare(lang):
    d, a, ext, _ = BASE[lang]
    c = dict(identical=0, line_endings=0, comment_or_layout=0, code=[], fork_only=[])
    for dp, _, fs in os.walk(os.path.join(fork, d)):
        for f in sorted(fs):
            if not f.endswith(ext):
                continue
            p = os.path.join(dp, f)
            r = os.path.relpath(p, os.path.join(fork, d))
            q = os.path.join(arch, a, r)
            if not os.path.isfile(q):
                c["fork_only"].append(r); continue
            x, y = read(p), read(q)
            nl = lambda b: b.replace(b"\r\n", b"\n")
            if x == y:
                c["identical"] += 1
            elif nl(x) == nl(y):
                c["line_endings"] += 1
            elif strip(nl(x).decode(), lang) == strip(nl(y).decode(), lang):
                c["comment_or_layout"] += 1
            else:
                c["code"].append(r)
    c["fork_only"].sort()
    return c


res = {"note": "static reading only; no proof assistant was run", "closures": {}, "archive_comparison": {}}
for k, (lang, root) in ROOTS.items():
    seen, outside = closure(lang, root)
    res["closures"][k] = {"root": root, "files": len(seen), "sha256": dict(sorted(seen.items())),
                          "outside_repository": sorted(outside)}
for lang in ("agda", "lean"):
    res["archive_comparison"][lang] = compare(lang)
with open(out, "w", encoding="utf-8") as h:
    json.dump(res, h, indent=1, ensure_ascii=False, sort_keys=True); h.write("\n")
for k, v in res["closures"].items():
    print(k, v["files"], "files,", len(v["outside_repository"]), "outside")
for k, v in res["archive_comparison"].items():
    print(k, {a: (b if isinstance(b, int) else b[:12]) for a, b in v.items()})
