# S08 · Does the formal theorem say what the paper says?

For a named human reader. About 45 minutes; no Agda or Lean needed. An AI cannot complete this control.

| | |
| --- | --- |
| Reader | |
| Date | |
| Paper copy used (arXiv version or archive) and its SHA-256 | |
| Had you seen `S08-DEVELOPER-READING.md` before finishing? | yes / no |

**Paper:** [arXiv:2612.27300](https://arxiv.org/abs/2612.27300), Section 6.1: Figure 7 and Theorem 6.1, with Figure 5 for the wire laws. The copy inside the authors' [proof archive](https://doi.org/10.5281/zenodo.24562505) is `paper.pdf`, 22 pages, SHA-256 `7ae395e82b5fb04c972b09fa9388172564ac8451ac24b20262cefea69dec3d77`, with Figure 7 on page 13. That file is dated 12 November and arXiv v1 is dated 16 December. We have not compared the two. **Please use arXiv v1**, and note any difference you see.

Answer each row **match**, **differs** or **unsure**. "Unsure" is a useful answer.

## Part A · Read Figure 7 first

Before turning to Part B, write each equation in your own words from the figure alone. Wire 0 is the bottom line and time runs left to right. Example of the style: "CNOT, control 1, target 0; then NOT on 1".

| Equation | Wires | Left side | Right side |
| --- | --- | --- | --- |
| T1 | | | |
| T2 | | | |
| T3 | | | |
| T4 | | | |
| T5 | | | |
| T6 | | | |
| T7 | | | |

Check while reading: which gates have an **open** control (T2, T4)? What does the text say an open control abbreviates?

## Part B · Compare with the formal rules

These drawings were generated from the Agda and Lean sources, which agree gate for gate. The program never sees the paper. Abbreviations are expanded, so more swaps appear than in the figure. `●` control, `⊕` target, `x` over `x` a swap of two neighbouring wires.

```
r1
  wire 0 ─⊕──⊕──   =   ─

r2
  wire 1 ─●──⊕──●──⊕──       ────
  wire 0 ─⊕─────⊕─────   =   ─⊕──

r3
  wire 1 ─●──x──●──x──●──       ─x──
  wire 0 ─⊕──x──⊕──x──⊕──   =   ─x──

r4
  wire 2 ─●──⊕──●──⊕──       ────
  wire 1 ─●─────●─────   =   ─●──
  wire 0 ─⊕─────⊕─────       ─⊕──

r5
  wire 2 ─x──●──x──       ─●──
  wire 1 ─x──●──x──   =   ─●──
  wire 0 ────⊕─────       ─⊕──

r6
  wire 2 ──────────●───────────       ────●─────●─────●─────
  wire 1 ─x──●──x──●──x──●──x──   =   ─x──●──x──●──x──●──x──
  wire 0 ─x──⊕──x──⊕──x──⊕──x──       ─x──⊕──x──⊕──x──⊕──x──

r7
  wire 3 ─●─────●──       ────●────────
  wire 2 ─●─────●──       ────●────────
  wire 1 ─⊕──●──⊕──   =   ─x──⊕──x──●──
  wire 0 ────⊕─────       ─x─────x──⊕──
```

Three groups of gates stand for one gate in another position. Please confirm each by following the wires.

| In the drawing | Stands for | Agrees? |
| --- | --- | --- |
| swap 0,1 · CNOT (1 → 0) · swap 0,1 | CNOT, control 0, target 1 | |
| swap 0,1 · Toffoli (2, 1 → 0) · swap 0,1 | Toffoli, controls 2 and 0, target 1 | |
| swap 0,1 · Toffoli (3, 2 → 1) · swap 0,1 | Toffoli, controls 3 and 2, target 0 | |

| Paper | Formal | Same wires, gates, order and sides? | Note |
| --- | --- | --- | --- |
| T1 | r1 | | |
| T2 | r2 | | |
| T3 | r3 | | |
| T4 | r4 | | |
| T5 | r5 | | |
| T6 | r6 | | |
| T7 | r7 | | |

One caution. Comments in the source say these rules were copied from Figure 1 of a different manuscript, on block normal forms. So the match with **this** paper's Figure 7 rests on your reading.

## Part C · Conventions and wire laws

| Question | Formal side | Paper says | Agrees? |
| --- | --- | --- | --- |
| C1. Order of composition | `w • v` (Agda) and `w * v` (Lean) run `w` first | | |
| C2. Basic CNOT and Toffoli | target on wire 0, controls directly above | | |
| C3. How a bit string is listed | wire 0 first | | |
| C4. Equal circuits | the same output for every input | | |
| C5. The swap (control S10) | a gate of its own, `Ex`; its laws are assumed, and r3 relates it to CNOTs | | |
| C6. Swap laws, Figure 5 (f), (g) | swapping twice is nothing; X, CX, CCX and the swap itself slide through swaps | | |
| C7. Other wire laws, Figure 5 (a) to (e) | words modulo associativity and unit; a rule may be moved up by one wire; gates on separate wires commute | | |
| C8. Extra wires | none: a four-wire derivation stays on four wires | | |

C3 may differ in listing order only. Does it change any claim? In C7 the paper uses parallel composition and the formal side uses shifting and commuting. Do they allow the same moves?

## Part D · Theorem 6.1, clause by clause

"Coverage" says what Stage 1 checked beyond the ordinary build. Restated: written out again in our own words and accepted by both systems. Nanoda: the second Lean kernel.

| Clause | Agda | Lean | Coverage | Says the same? |
| --- | --- | --- | --- | --- |
| D1. Soundness on any number of wires | `soundᴿ`, for all `n` | `soundR`, for all `n` | restated, Nanoda | |
| D2. Completeness, one wire | `complete₁` | `complete₁` | restated | |
| D3. Completeness, two wires | `complete₂` | `complete₂` | restated | |
| D4. Completeness, three wires | `complete₃` | `complete₃` | restated | |
| D5. Completeness, four wires | `completeᴿ` | `completeR` | restated, Nanoda | |
| D6. Circuits form a group; isomorphic to Sym(2ᵏ), k = 1, 2, 3 | `presentation₁` to `presentation₃` | the same names | build only | |
| D7. The same for Alt(16), k = 4 | `presentationᴿ` | `presentationR`, `group₄` | restated | |

Files: [Agda theorem](../../../../Agda/Examples/Groups/Alt16-RevCir/MainTheorem.agda) · [Lean theorem](../../../../Lean/QCert/Alt16RevCir/MainTheorem.lean) · [Agda rules](../../../../Agda/Examples/Groups/Alt16-RevCir/Theory.agda) · [Lean rules](../../../../Lean/QCert/Alt16RevCir/Theory.lean)

Questions for D6 and D7:

1. The paper's map sends a circuit to its permutation of **bit strings**. The formal groups permute **numbers** 0 to 2ᵏ − 1, with a fixed numbering of the bit strings. The link is `⟦⟧ᴬ-sem` in Agda, and `semA_sem` (four wires) and `perm_at` (fewer) in Lean. Is that the isomorphism the paper means? ______
2. Lean states the result in the opposite group, since Mathlib composes permutations right to left. `group₄` turns it back for four wires. Is that acceptable as the same claim? ______
3. Is any width or condition present on one side only? ______

**Outside this control.** The paper calls independence of the seven equations, and completeness on five or more wires, open. Please do not read either into a match here.

## Result

| | |
| --- | --- |
| Part B: rows that differ or are unsure | |
| Part C: rows that differ or are unsure | |
| Part D: rows that differ or are unsure | |
| **S08** | PASS (all match) / FAIL (a real difference) / BLOCKED (unsure remains) |
| **S10**, from C5 and C6 | PASS / FAIL / BLOCKED |
| Name | |

A harmless difference in presentation is a match with a note. Return this file with the VPS result; it is added under a new name, and this blank stays as it is.
