#!/usr/bin/env python3
"""Draw r1 to r7 as text circuits from both formal sources. usage: draw_rules.py SUBJECT

Reads the rules with the two sealed Stage 1 transcription programs and draws each word gate by gate,
abbreviations expanded. It never sees the paper. Stops if the Agda and Lean words differ.
Top line is the highest wire, bottom line is wire 0, time runs left to right.
● control, ⊕ target, x and x the two ends of a swap.
"""
import importlib.util, sys
from pathlib import Path
T = Path(__file__).resolve().parents[2] / "stage1/tools"; subject = sys.argv[1]


def load(n):
    sys.argv = [n, subject]
    s = importlib.util.spec_from_file_location(n, T / f"{n}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


A, L = load("transcribe_agda").rules, load("transcribe_lean").rules
SHAPE = {"X": "⊕", "CX": "⊕●", "CCX": "⊕●●", "Ex": "xx"}  # from wire 0 upwards


def draw(word, n):
    rows = [f"wire {w} ─" for w in range(n)]
    for g, d in word:
        for w in range(n):
            rows[w] += (SHAPE[g][w - d] if d <= w < d + len(SHAPE[g]) else "─") + "──"
    return rows[::-1]


norm = lambda w: [(g, int(d)) for g, d in w]
for r in sorted(A):
    n = A[r]["wires"]
    for s in ("left", "right"):
        assert norm(A[r][s]) == norm(L[r][s]), (r, s)
    a, b = draw(A[r]["left"], n), draw(A[r]["right"], n)
    w = max(map(len, a)); print(f"{r}")
    for i, (x, y) in enumerate(zip(a, b)):
        print(f"  {x:<{w}}   {'=' if i == len(a) // 2 else ' '}   {y[7:]}")
    print()
