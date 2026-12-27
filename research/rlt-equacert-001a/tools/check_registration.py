#!/usr/bin/env python3
"""Check the sealed registration. Runs no control and no proof assistant.

usage: python3 -I tools/check_registration.py        (from any directory)
"""
import hashlib, json, pathlib, re, subprocess, sys

here = pathlib.Path(__file__).resolve().parents[1]
repo = here.parents[1]
bad = []


def need(ok, msg):
    if not ok:
        bad.append(msg)


listed = {}
for line in (here / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
    digest, name = line.split("  ", 1)
    listed[name] = digest
    p = repo / name
    need(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == digest, f"seal: {name}")
present = {str(p.relative_to(repo)) for p in here.rglob("*") if p.is_file()
           and p.name != "MANIFEST.sha256" and "amendments" not in p.parts and "__pycache__" not in p.parts}
need(present <= set(listed), f"unsealed files: {sorted(present - set(listed))}")

data = json.loads((here / "controls.json").read_text(encoding="utf-8"))
ids = [c["id"] for c in data["controls"]]
need(len(ids) == len(set(ids)) == data["count"], "control ids or count")
need(all(c["status"] == "NOT_RUN" for c in data["controls"]), "a control is not NOT_RUN")
need(all(c[k] for c in data["controls"] for k in ("title", "method", "expected", "fail", "stage")), "empty field")
text = "".join((here / f).read_text(encoding="utf-8") for f in ("REGISTRATION.md", "CORRESPONDENCE.md", "PHASE-0-SOURCE-REVIEW.md"))
need(set(re.findall(r"\b[PALSQN]\d\d\b", text)) <= set(ids), "a document names an unknown control")

pins = json.loads((here / "pins.json").read_text(encoding="utf-8"))["subject"]
git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout.strip()
need(git("rev-parse", pins["commit"] + "^{tree}") == pins["tree"], "subject tree")
for path, oid in pins["objects"].items():
    need(git("rev-parse", f"HEAD:{path}") == oid, f"upstream object changed: {path}")
changed = git("diff", "--name-status", pins["commit"], "HEAD").splitlines()
need(all(re.match(r"A\t(research/rlt-equacert-001a/|plans/RLT-EQUACERT-001)", l) for l in changed), "a change outside the study")

print("\n".join("PROBLEM " + b for b in bad) or f"REGISTRATION INTACT: {len(listed)} sealed files, {len(ids)} controls, all NOT_RUN")
sys.exit(bool(bad))
