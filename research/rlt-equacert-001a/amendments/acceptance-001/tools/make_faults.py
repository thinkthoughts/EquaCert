#!/usr/bin/env python3
"""Write the faulty copies for N01, N02 and N14. usage: make_faults.py SUBJECT CHECKED_AGDA OUT

N01, N02: rule r7 loses the final CX of its right side, which makes it false.
N14: rule r7 and its soundness line are removed. Upstream files are only read.
"""
import shutil, sys
from pathlib import Path
sub, checked, out = map(Path, sys.argv[1:])


def once(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)


rel = "Agda/Examples/Groups/Alt16-RevCir/Theory.agda"
a = (sub / rel).read_text(encoding="utf-8")
r7 = "  r7 : 4 TRel, CCX ↑ • CX • CCX ↑          === CCX₃₂₀ • CX\n"
for name, text in (("agda-false-r7", once(a, r7, r7.replace("CCX₃₂₀ • CX", "CCX₃₂₀"))),
                   ("agda-no-r7", once(once(a, r7, ""), "  trel-sound {w = w} {v} r7 = same-sound w v refl\n", ""))):
    shutil.rmtree(out / name, ignore_errors=True)
    shutil.copytree(checked, out / name)
    (out / name / rel).write_text(text, encoding="utf-8")
l = (sub / "Lean/QCert/Alt16RevCir/Theory.lean").read_text(encoding="utf-8")
r7 = "  | r7 : TRel 4 (shift CCX * CX * shift CCX) (CCX₃₂₀ * CX)\n"
(out / "N01_Theory.lean").write_text(once(l, r7, r7.replace("(CCX₃₂₀ * CX)", "CCX₃₂₀")), encoding="utf-8")
(out / "N14_Theory.lean").write_text(once(once(l, r7, ""), "  | _, _, _, .r7 => same_sound _ _ (by decide +kernel)\n", ""), encoding="utf-8")
print("written")
