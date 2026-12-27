#!/usr/bin/env python3
"""A05, A06: options, postulates and primitives of every module the A01 log names.
usage: agda_census.py A01.log WORK OUT.json"""
import collections, json, re, sys
log, work, out = sys.argv[1:]
files = re.findall(r"Checking (\S+) \((.+?\.l?agda(?:\.md)?)\)", open(log, encoding="utf-8").read())


def group(p):
    for k, g in (("/agda-src/", "project"), ("/euc/", "EucDomain"), ("/stdlib-2.4/", "stdlib")):
        if k in p:
            return g
    return "Agda builtin"


def code(s):
    s = re.sub(r"\{-(?!#).*?-\}", "", s, flags=re.S)
    return re.sub(r"(?m)(^|\s)--[ \-].*$", "", s)


n = collections.Counter(); opts = collections.defaultdict(collections.Counter); r = dict(without_safe=[], postulate=[], primitive=[])
for m, p in files:
    g = group(p); n[g] += 1; s = open(p, encoding="utf-8").read()
    o = " ".join(re.findall(r"\{-#\s*OPTIONS([^#]*)#-\}", s)).split()
    for x in o:
        opts[g][x] += 1
    if "--safe" not in o:
        r["without_safe"].append([g, m])
    if re.search(r"\bpostulate\b", code(s)):
        r["postulate"].append([g, m])
    if re.search(r"(?m)^\s*primitive\b", code(s)):
        r["primitive"].append([g, m])
r = dict(total=len(files), modules=dict(n), options={k: dict(v) for k, v in opts.items()}, **r)
json.dump(r, open(out, "w"), indent=1); print(json.dumps(r))
