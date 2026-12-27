# RLT-EQUACERT-001A · Research registration

**Independent Cross-Kernel Verification of Quantum Circuit Equational Theories**

Registered 2026-12-27 on branch `rlt-equacert-001a` of `thinkthoughts/EquaCert`. Prepared by Claude for Dan Hawkley (RLT). Status: **REGISTERED, NOT APPROVED. Every control is NOT_RUN.** Execution needs Dan's written approval.

Dan's instruction ended "a sealed research registration covering:" and the list that followed did not arrive. The coverage below comes from the RLT record in `sister` and the priorities he stated. He may amend it at the gate.

## Questions

1. **Replay.** Do pinned toolchains accept the scoped proofs from a clean start, and on which assumptions?
2. **Statement correspondence.** Do the Agda and Lean theorems say the same thing? Where do they differ?
3. **Semantic correspondence.** What supports the claim that both sides mean the same circuits, and what stays unproved?

Acceptance by both kernels answers question 1 only. **No semantic equivalence is inferred from it.**

## Scope

| Priority | Claim | Agda | Lean |
| --- | --- | --- | --- |
| 1 | Seven rules complete for four-wire reversible circuits, with widths 1 to 3 and soundness | `Alt16-RevCir/MainTheorem.agda`: `completeᴿ`, `soundᴿ`, `presentationᴿ`, `complete₁` to `complete₃` | `Alt16RevCir/MainTheorem.lean`: `completeR`, `soundR`, `presentationR`, `complete₁` to `complete₃` |
| 2 | Qudit Clifford comparison, odd prime p, every width | `Clifford+MinusOne/Qupit/MainTheorem.agda`: `presentation`, `complete`, `sound` | `QuditClifford/Theorem.lean`: `theorem_4_10`, `complete`; `Theory.lean`: `sound` |

Out of scope: the other fifteen rows of Table 1, new proofs, independence of the seven rules, five or more wires, performance claims, and the generator scripts.

## Pins

Subject: fork commit `8636c25b2385105b7d54b54c5a6dae5416beee7f`. Agda 2.8.0 (`3d04bacca842729f9c0869b9287256321b5f450f`), standard library 2.4 (`2a5a0dec0a3cb5c87468ce101388a513d39dbf10`), EucDomain `948db98b7786196defa0e8c3851ce9ba2115684d`, Lean 4.30.0 (`d024af099ca4bf2c86f649261ebf59565dc8c622`), Mathlib `c5ea00351c28e24afc9f0f84379aa41082b1188f`. Full list: [pins.json](pins.json). File digests of the four import closures: [source-closure.json](source-closure.json).

Digests of the toolchain binaries and the revisions of Nanoda, `lean4export` and OxiLean are not fixed yet. They must be registered in an amendment before stage 1 uses them.

## Method

| Lane | What it does | Controls |
| --- | --- | --- |
| P · identity | Pins, archive digest, clean start, upstream unchanged | P01 to P05 |
| A · Agda | Clean rebuild, `--safe` forced, statements restated in our own probe file, option and postulate census | A01 to A06 |
| L · Lean | Clean project rebuild, statements restated in a probe, our own axiom traversal beside `#print axioms`, axiom statements compared, replay by a second checker | L01 to L09 |
| S · reversible correspondence | Two separate transcriptions, word equality, semantics on every state, group orders | S01 to S10 |
| Q · qudit correspondence | Word comparison, exact matrices over ℚ(ζ_p), the Agda model evaluated beside them, tracing of the target group | Q01 to Q10 |
| N · negative controls | Planted faults with registered outcomes | N01 to N14 |

Each control's method, expected outcome and failure rule is in [controls.json](controls.json). Work happens in scratch copies. Transcriptions are written separately from the Agda and the Lean source, and are compared only when both are committed.

**Asymmetry.** Lean terms can be exported to a second kernel. Agda has no comparable independent checker, so an Agda pass rests on one implementation. The report must say so.

**Limits inherited from RLT.** The accepted RLT-RV adapter recognises permitted axioms by name (RV-DEV-017) and can miss dependencies behind literals (RV-DEV-018). Neither correction is accepted yet. This study therefore uses its own checks L05 and L06 and gives no RLT-RV verdict.

## Negative controls worth noting

- **N09, reversed word order.** Every reversible gate is its own inverse, so reversing all words keeps every rule true. Semantic tests cannot see this fault. Only word comparison can, and it should flag exactly r2, r4 and r7, since both sides of the other four are palindromes.
- **N10, wrong global phase.** Reading the scalar generator as ω in place of −ω should keep all sixteen qudit rules true, while νᵖ and the empty circuit become equal matrices. Soundness tests alone therefore cannot establish correct scalar semantics.
- **N14, rule r7 removed.** The proof should stop checking. That shows the proof uses r7. It does **not** show r7 is independent.

## Outcomes

Per control: `PASS`, `FAIL`, `BLOCKED`, `UNSUPPORTED`, `NOT_RUN`. Resource exhaustion, timeouts and missing tools are `BLOCKED`, never `FAIL` or `PASS`. A feature a second checker lacks is `UNSUPPORTED`. An outcome other than the registered one is a deviation: it is kept and reported, and the expectation is never edited afterwards.

Reported separately, never merged into one verdict: replay in Agda, replay in Lean, second-kernel replay, dependencies, statement correspondence, semantic correspondence, correspondence with the paper, independence of the run.

**Ceilings, whatever passes:**

| Claim | Strongest result 001A can give |
| --- | --- |
| Four-bit, across systems | statements correspond by inspection, with exhaustive agreement of the finite semantics; formal bridge `NOT_ESTABLISHED` |
| Qudit, across systems | rules correspond modulo named laws; semantic targets differ; equivalence `NOT_ESTABLISHED` |
| Agreement with the paper | human reading, by a named reader |

A finite check at p = 3, 5, 7 is evidence for those primes only.

## Stages and stops

1. **Stage 0:** tools installed, digests registered by amendment, disk and memory measured.
2. **Stage 1:** reversible lanes P, A, L, S and their negative controls. Stop and report.
3. **Stage 2:** qudit lanes and their negative controls. Stop and report.
4. **Acceptance:** replay on Dan's server or by another person. The preparer's own run is a developer result.

Proposed limits: 6 hours per stage, one heavy build at a time, 20 GB kept free. Stop at once if a pin mismatches, an upstream file changes, or a possible soundness defect appears. A possible defect is recorded privately for Dan first.

The paper reports about 43 seconds of Agda time for Section 6 with shared libraries already checked, and 499 s (Agda) and 197 s (Lean) for the qudit row, excluding common files. The archive's full verification used 11.9 GiB RAM and 24.4 GiB swap. This workspace has 2 cores and about 7 GiB RAM, so the qudit Agda lane may be `BLOCKED` here. The Mathlib cache size is unmeasured.

## Conduct

Upstream sources stay unmodified and `main` stays unchanged. Work goes only to the fork, on this branch. The authors are not contacted and nothing is posted upstream. Xiaoning Bian's reply is recorded as interest only: no endorsement, participation or commitment is implied. Attribution of the theorems and formalizations stays with their authors. AI assistance in this study is disclosed in every report.

Files listed in `MANIFEST.sha256` are frozen. Changes are made by a dated amendment in a separate file, before the affected control runs.

## Decisions requested

- **D1.** Approve, amend or decline this registration, including the coverage inferred above.
- **D2.** Approve stage 0 and stage 1 only, or both stages.
- **D3.** Where to run: this workspace, or a machine with at least 16 GB RAM.
- **D4.** Keep the fork commit as subject. The newer upstream commits leave the scoped files unchanged.
- **D5.** Second Lean checker: Nanoda (proposed), with OxiLean optional.
