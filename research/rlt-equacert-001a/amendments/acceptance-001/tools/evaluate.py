#!/usr/bin/env python3
"""Compare an acceptance run with the outcomes fixed in this handoff. usage: evaluate.py WORK HANDOFF

Writes WORK/results.json and WORK/RESULT.md. Outcomes: PASS, FAIL, BLOCKED, UNSUPPORTED, NOT_RUN.
A step that was stopped by time or memory is BLOCKED. S08 is a person's reading and is never set here.
Exit 0 only for REPLAY_PASS or REPLAY_PASS_WITH_NOTES.
"""
import collections, json, re, sys
from pathlib import Path
W, H = Path(sys.argv[1]), Path(sys.argv[2])
X = json.loads((H / "expected.json").read_text(encoding="utf-8"))
R, notes = {}, []


def st(i):
    f = W / "status" / i
    return int(f.read_text().split()[1]) if f.exists() else None


def log(i):
    f = W / "logs" / f"{i}.log"
    return f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""


def put(i, o, d):
    R[i] = {"outcome": o, "detail": d}


STOP = r"Heap exhausted|out of memory|Out of memory|Cannot allocate memory|std::bad_alloc"
NET = r"Could not resolve host|curl: \(\d+\)|Connection (?:refused|timed out|reset)|unable to access"


PRE = {"P03": ["P01"], "P04": ["P01", "P03a"], "P05": ["P01"], "A": ["P01", "P03a", "agda-get"], "A03": ["A01"], "A05": ["A01"], "A06": ["A01"],
       "L01": ["P01", "lean-get"], "L": ["L01"], "S": ["P01"], "S07": ["A01", "L01"], "N02": ["A01", "fault-files"], "N05": ["A01"], "N06": ["A01"],
       "N01": ["L01", "fault-files"], "N03": ["L01"], "N04": ["L01"], "N07": ["A01", "L01"], "N08": ["P01"], "N09": ["P01"], "N13": ["A01"], "N14": ["A01", "L01", "fault-files"]}


def blocked(i):
    """A control whose groundwork did not succeed says nothing about the subject."""
    miss = [s for s in PRE.get(i, PRE.get(i[0], [])) if st(s) != 0]
    if miss:
        put(i, "BLOCKED", "an earlier step did not succeed: " + ", ".join(miss))
    return bool(miss)


def check(i, steps, test, good):
    """Judge control i from its steps; test() returns True, or a text that says what is wrong."""
    if blocked(i):
        return
    steps = steps if isinstance(steps, list) else [steps]
    c = [st(s) for s in steps]
    if None in c:
        return put(i, "NOT_RUN", "step missing: " + ", ".join(s for s, k in zip(steps, c) if k is None))
    if any(k in (124, 137, 139) for k in c) or any(re.search(STOP, log(s)) for s in steps):
        return put(i, "BLOCKED", f"stopped by a resource limit, exit {c}")
    if any(k == 127 for k in c):
        return put(i, "BLOCKED", "a program was missing")
    if any(k and re.search(NET, log(s)) for s, k in zip(steps, c)):
        return put(i, "BLOCKED", "a download failed")
    try:
        t = test()
    except Exception as e:
        t = f"output not as expected: {type(e).__name__}: {e}"
    put(i, "PASS" if t is True else "FAIL", good if t is True else str(t))


zero = lambda *s: all(st(i) == 0 for i in s) or f"exit codes {[st(i) for i in s]}"
has = lambda i, *t: all(x in log(i) for x in t) or f"missing in {i}.log: {[x for x in t if x not in log(i)]}"


def both(*c):
    return next((x for x in c if x is not True), True)


p = X["pins"]
check("P01", "P01", lambda: both(zero("P01"), has("P01", p["subject"], p["tree"], p["agda_tree"], p["lean_tree"], p["subject"] + "\trefs/heads/main")), "commit, trees and fork main as pinned")
check("P02", "P02", lambda: both(zero("P02"), has("P02", "4845 MANIFEST.sha256", p["paper_pdf"])), "archive digest, manifest and paper.pdf as recorded")
check("P03", ["P03a", "P03b"], lambda: zero("P03a", "P03b"), "all library revisions as pinned")
check("P04", "P04", lambda: zero("P04"), "no compiled project, agda-stdlib or EucDomain file at the start")
check("P05", "P05", lambda: both(zero("P05"), has("P05", p["subject"] + "\trefs/heads/main")), "subject and fork main unchanged")
A = X["agda"]
check("A01", ["agda-get", "A01"], lambda: both(zero("agda-get", "A01"), has("agda-get", p["agda_binary"]), len(re.findall(r"Checking \S+ \(", log("A01"))) == A["modules"] or "module count differs"), f"accepted, {A['modules']} modules, --safe forced")
check("A03", "A03", lambda: both(zero("A03"), has("A03", "Checking A03Probe")), "six statements restated and accepted")


def census():
    d = json.loads((W / "ev/agda-census.json").read_text())
    if d["total"] != A["modules"]:
        return f"{d['total']} modules"
    return d


check("A05", "A05", lambda: (lambda d: d if isinstance(d, str) else (not d["without_safe"] and set(d["options"]["project"]) == {"--safe", "--cubical-compatible"}) or f"options {d['options'].get('project')}, without --safe {d['without_safe']}")(census()), "--safe in every module; no weakening option in project code")
check("A06", "A06" if (W / "status/A06").exists() else "A05", lambda: (lambda d: d if isinstance(d, str) else sorted(d["postulate"]) == A["postulate"] or f"postulates {d['postulate']}")(census()), "no postulate outside Agda's own Char and String modules")

L = X["lean"]
check("L01", ["lean-get", "L01"], lambda: both(zero("lean-get", "L01"), has("lean-get", p["lean_binary"], p["leanchecker_binary"]), has("L01", "Build completed successfully")), "build completed")


def axioms():
    t = log("L03"); bad = []
    for n in L["targets"]:
        m = re.search(re.escape(n) + r"' depends on axioms: \[([^\]]*)\]", t)
        if not m or not set(re.split(r",\s*", m[1].strip())) <= set(L["axioms"]):
            bad.append(n)
    return not bad or f"axioms not as permitted or not shown: {bad}"


check("L03", "L03", lambda: both(zero("L03"), "error" not in log("L03") or "error in the probe"), "six statements restated and accepted")
check("L04", "L03", axioms, "subset of propext, Classical.choice, Quot.sound")


def traversal(n):
    t = log("L05")
    for name, c in L["closure"].items():
        if n == 5 and not re.search(re.escape(name) + rf": {c} constants, .* 0 missing", t):
            return f"closure of {name} differs"
    if n == 6 and (re.search(r"statement as in Init false|permitted false", t) or t.count("statement as in Init true, permitted true") != L["axiom_lines"]):
        return "an axiom statement differs or an axiom is not permitted"
    return zero("L05")


check("L05", "L05", lambda: traversal(5), "own traversal: same closures as the developer run, none missing")
check("L06", "L05", lambda: traversal(6), "axiom statements equal those of the pinned Init")
check("L07", "L07", lambda: both(zero("L07"), has("L07", f"modules {L['modules']} failed 0")), f"{L['modules']} project modules accepted")

# the export: same bytes, or same declarations in another order, or the same up to names of binders
K = X["export"]; canon = {}
try:
    canon = json.loads(log("canon"))
    byte = K["sha256"] in log("export")
    K_state = "SAME_BYTES" if byte else "SAME_DECLARATIONS" if canon["full"] == K["full"] else "SAME_UP_TO_BINDERS" if canon["core"] == K["core"] else "DIFFERENT"
except Exception:
    K_state = "NOT_AVAILABLE"
if K_state in ("DIFFERENT", "SAME_UP_TO_BINDERS", "SAME_DECLARATIONS"):
    notes.append(f"export: {K_state}. The checkers' verdicts concern this machine's export.")
if K_state == "DIFFERENT":
    ref = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in __import__("gzip").open(H / "reference/inventory.tsv.gz", "rt", encoding="utf-8")}
    got = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in open(W / "ev/inventory.tsv", encoding="utf-8")}
    (W / "ev/export-difference.json").write_text(json.dumps({"only_reference": sorted(set(ref) - set(got)), "only_here": sorted(set(got) - set(ref)),
        "changed": sorted(n for n in set(ref) & set(got) if ref[n][3] != got[n][3])}, indent=1, ensure_ascii=False), encoding="utf-8")

inner = {}


def nanoda():
    rows = [json.loads(l) for l in open(W / "ev/nanoda.jsonl", encoding="utf-8")]
    v = {r["name"]: r for r in rows}; c = collections.Counter(r["kind"] for r in rows)
    inner.update(total=len(rows), kinds=dict(c), verified=sum(r["verdict"] == "verified" for r in rows), names=v)
    if len(v) != len(rows):
        return "a name is reported twice"
    bad = [r["name"] for r in rows if r["verdict"] != "verified"]
    if bad:
        return f"{len(bad)} declarations not verified, first {bad[:3]}"
    if any(v.get(t, {}).get("verdict") != "verified" for t in K["targets"]):
        return "a target is absent"
    n = canon["counts"]
    want = canon["native_records"] + n["ctors inside inductive records"] + n["recs inside inductive records"]
    return len(rows) == want or f"{len(rows)} verdicts for {want} declarations in the export"


check("L08", ["export", "canon", "L08"], lambda: both(zero("export", "canon", "L08"), nanoda()), "Nanoda verified every declaration of the export, both targets included")

oxi = {}


def oxilean():
    d = json.loads((W / "ev/oxilean.json").read_text(encoding="utf-8")); D = {x["name"]: x for x in d["decls"]}
    un = [x["name"] for x in d["decls"] if x["verdict"] == "unsupported"]
    why = {n: f["feature"] for f in d["unsupported_features"] for n in f["decls"]}
    kind = lambda f: "resource" if f.startswith("resource limit exceeded") or "deadline" in f or "timeout" in f else "dependency" if f == "dependency on an unsupported declaration" else "feature"
    c = collections.Counter(kind(why.get(n, "unlisted")) for n in un)
    oxi.update(totals=d["totals"], reasons=dict(c), roots=[n for n in un if kind(why.get(n, "")) != "dependency"],
               targets={t: D[t]["verdict"] for t in K["targets"]}, records=len(D))
    return d, c


try:
    ox = st("L08b")
    if blocked("L08b"):
        pass
    elif ox is None:
        put("L08b", "NOT_RUN", "step missing")
    elif not (W / "ev/oxilean.json").exists():
        put("L08b", "BLOCKED", f"no report, exit {ox}")
    else:
        d, c = oxilean(); t = d["totals"]; s = f"{t['verified']} verified, {t['unsupported']} unsupported, {t['rejected']} rejected; reasons {dict(c)}"
        if t["rejected"]:
            put("L08b", "FAIL", s + ". Examine against OXI-001-F1 before calling it a rejection")
        elif c["feature"]:
            put("L08b", "UNSUPPORTED", s)
        elif c["resource"]:
            put("L08b", "BLOCKED", s + ". Work budget reached; no missing feature reported")
        else:
            put("L08b", "PASS", s)
        if t["verified"] != K["oxilean"]["verified"] or sorted(oxi["roots"]) != K["oxilean"]["roots"]:
            notes.append("OxiLean's counts or stopping point differ from the developer run.")
        if inner:
            miss = [n for n in inner["names"] if n not in {x["name"] for x in d["decls"]}]
            oxi["nanoda_only_kinds"] = dict(collections.Counter(inner["names"][n]["kind"] for n in miss))
            if set(oxi["nanoda_only_kinds"]) - {"ctor", "recursor"} or inner["total"] - len(miss) != oxi["records"]:
                notes.append("The two checkers' declaration lists are not reconciled by constructors and recursors.")
except Exception as e:
    put("L08b", "BLOCKED", f"report not readable: {e}")

try:
    S = {m[0]: m[1] for m in re.findall(r"(?m)^([SN]\d\d) (\w+) ", log("S"))}
except Exception:
    S = {}
for i, d in (("S01", "25 gate placements equal"), ("S02", "14 rule sides identical"), ("S03", "5 swap laws identical"), ("S04", "structural instances equal, widths 1 to 4"),
             ("S05", "constructors correspond; formal bridge NOT_ESTABLISHED"), ("S06", "random circuits agree"), ("S09", "rules hold; group orders as registered"),
             ("N08", "planted gate error found"), ("N09", "reversal found at r2, r4, r7 only")):
    check(i, "S", lambda i=i: S.get(i) == "PASS" or f"reported {S.get(i)}", d)
check("S07", ["A03", "L03"], lambda: zero("A03", "L03"), "both probes accept the same six statements; widths and hypotheses are for the operator to read")
R["S08"] = {"outcome": "NOT_RUN", "detail": "a named person fills in S08-CHECKLIST.md"}
R["S10"] = {"outcome": "NOT_RUN", "detail": "answered in part C of S08-CHECKLIST.md"}


def fails(i, *t):
    return both(st(i) not in (0, None) or "it was accepted", has(i, *t))


def planted(i, steps, test, good):
    if blocked(i):
        return
    c = [st(s) for s in steps]
    if None in c:
        return put(i, "NOT_RUN", "step missing")
    if any(k in (124, 137, 139) for k in c):
        return put(i, "BLOCKED", f"stopped by a resource limit, exit {c}")
    t = test(); put(i, "PASS" if t is True else "FAIL", good if t is True else str(t))


planted("N01", ["N01"], lambda: fails("N01", "proved that the proposition", "is false"), "false r7 refused by decide")
planted("N02", ["N02"], lambda: fails("N02", "Theory.agda:115", "[UnequalTerms]"), "false r7 refused in Theory.agda")
planted("N03", ["N03"], lambda: fails("N03", "axiom sorryAx", "permitted false"), "sorryAx reported")
planted("N04", ["N04"], lambda: fails("N04", "axiom QCert.propext: statement as in Init false"), "look-alike axiom refused by statement")
planted("N05", ["N05-agda"], lambda: fails("N05-agda", "SafeFlagPostulate"), "postulate refused")
planted("N06", ["N06-agda"], lambda: fails("N06-agda", "UnsolvedInteractionMetas"), "hole refused")
planted("N07", ["N07-agda", "N07-lean"], lambda: both(fails("N07-agda", "error"), fails("N07-lean", "ype mismatch")), "wrong theorem refused in both systems")
planted("N14", ["N14-agda", "N14-lean"], lambda: both(fails("N14-agda", "r7"), fails("N14-lean", "Unknown constant `QCert.Alt16RevCir.TRel.r7`")), "both proofs stop without r7; no evidence about independence")
if blocked("N13"):
    pass
elif None in (st("N13-memory"), st("N13-time")):
    put("N13", "NOT_RUN", "step missing")
else:
    ok = st("N13-memory") == 251 and "Heap exhausted" in log("N13-memory") and st("N13-time") == 124
    put("N13", "PASS" if ok else "FAIL", f"exit {st('N13-memory')} for memory and {st('N13-time')} for time")
if st("X01") is not None:
    rows = [json.loads(l) for l in open(W / "ev/x01.jsonl", encoding="utf-8")]
    v = {r["name"]: r["verdict"] for r in rows}; bad = [t for t in K["extended_targets"] if v.get(t) != "verified"]
    put("X01", "PASS" if st("X01") == 0 and not bad and set(v.values()) == {"verified"} else "FAIL", f"{len(rows)} declarations; targets not verified: {bad}")

ids = re.findall(r"\b[0-9a-f]{64}\b", log("identity")); K2 = X["binaries"]
for tool, d in zip(("nanoda", "oxilean"), ids):
    if d not in K2[tool]:
        notes.append(f"{tool} binary {d[:16]} is on no RLT record. Identity rests on source and recipe; the C runtime is in logs/identity.log.")

need = [i for i in X["required"] if i not in ("S08", "S10")]
o = {i: R[i]["outcome"] for i in need}
if "FAIL" in o.values() or R["L08b"]["outcome"] == "FAIL":
    verdict = "REJECTED_PENDING_REVIEW"
elif set(o.values()) != {"PASS"}:
    verdict = "INCOMPLETE"
elif K_state == "DIFFERENT":
    verdict = "HELD_EXPORT_DIFFERS"
else:
    verdict = "REPLAY_PASS_WITH_NOTES" if notes else "REPLAY_PASS"
inner.pop("names", None)
out = {"study": "RLT-EQUACERT-001A", "stage": 1, "kind": "replay on another machine", "verdict": verdict, "scope": "machine-checked controls; S08 and S10 need a person",
       "handoff_commit": (W / "ev/handoff-commit.txt").read_text().strip() if (W / "ev/handoff-commit.txt").exists() else None,
       "export": K_state, "binaries": ids, "nanoda": inner, "oxilean": oxi, "notes": notes, "outcomes": dict(sorted(R.items()))}
(W / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
md = ["# RLT-EQUACERT-001A Stage 1 · replay result", "", f"**{verdict}** · export {K_state} · {dict(collections.Counter(x['outcome'] for x in R.values()))}", "",
      "This covers the machine-checked controls. S08 and S10 wait for a named person. Dan decides on acceptance.", "", "| Control | Outcome | Detail |", "| --- | --- | --- |"]
md += [f"| {i} | {r['outcome']} | {r['detail'].replace('|', '/')} |" for i, r in sorted(R.items())]
md += ["", "Notes:", ""] + [f"- {n}" for n in notes] if notes else []
(W / "RESULT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md[2:3] + [f"{i:5} {r['outcome']:12} {r['detail'][:110]}" for i, r in sorted(R.items())] + notes))
sys.exit(0 if verdict.startswith("REPLAY_PASS") else 1)
