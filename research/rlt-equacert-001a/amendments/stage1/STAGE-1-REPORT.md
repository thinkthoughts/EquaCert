# RLT-EQUACERT-001A · Stage 1 report, four-bit reversible circuits

2026-12-27 · **Developer result: 36 PASS, 1 UNSUPPORTED, 1 NOT_RUN of 38 · awaiting independent acceptance**

Subject: EquaCert `8636c25b2385105b7d54b54c5a6dae5416beee7f`. Rules and theorems are by Xiaoning Bian, Sarah Meng Li, John van de Wetering and Yuan Feng. This run was prepared and executed by Claude for Dan Hawkley, and the authors also report using Claude and Codex agents. They have not taken part in or endorsed it.

## What the run supports

| Dimension | Result |
| --- | --- |
| Replay in Agda 2.8.0 | accepted from a clean start with `--safe` |
| Replay in Lean 4.30.0 | accepted; built in four parts because of interruptions |
| Second kernel, Nanoda (required) | all 11,111 exported declarations verified, `completeR` and `soundR` included |
| Third checker, OxiLean (attempted) | 0 rejected; `soundR` verified; `completeR` **unsupported**, because one lemma exceeds the work budget |
| Dependencies | Lean: `propext`, `Classical.choice`, `Quot.sound`, with the statements of the pinned distribution. Agda: no project postulate |
| Statement correspondence | same rules, laws, widths, hypotheses and direction in both systems |
| Semantic correspondence | equal on all gate placements and on 40,000 random circuits; formal bridge `NOT_ESTABLISHED` |
| Correspondence with the paper | `NOT_RUN`: S08 needs a named human reader |
| Independence of the run | none claimed |

In words: pinned Agda and Lean both accept that the seven rules, with the wire laws, are sound at every width and complete for circuits on one to four wires. A second Lean kernel agrees. By source reading and finite checks, the two theorems speak about the same circuits.

**What this leaves open.** Both kernels accepting is no proof of semantic equivalence. Section 6 in Lean is a translation of the Agda development, so a shared error in definitions would pass both. Agda has no comparable second checker. Nothing here bears on whether the seven rules are independent.

## Planted faults

All eleven behaved as registered. N09 is the instructive one: with every word reversed, all rules remain true, and only the word comparison notices, at r2, r4 and r7. Semantic testing alone would have missed it.

## Deviations and defects, all ours

1. L01 ran in four parts: two 580 s and 570 s limits, one restart of the environment, one completion. An earlier launch failed because a timing tool was missing. Each part is logged.
2. The Mathlib cache lacked one file, so Lake rebuilt 917 Mathlib modules from source.
3. Our traversal program failed to compile twice before its first real run, and our first Nanoda configuration was refused. Neither checked anything; the logs are kept.
4. The comparison program was committed before its first run but pushed after it. The transcriptions were pushed before.
5. A second OxiLean attempt with a larger budget hit its 575 s limit.
6. The OxiLean executable digest differs from earlier RLT records for the same source.
7. Commit `8f890e4` edited the sealed plan file to update its status. The seal checker caught it in a fresh clone, and the next commit restored the registered bytes. Current status lives in this report.

No defect in EquaCert was found in this scope.

## Evidence

[results.json](results.json) has every outcome. `evidence/` holds logs, the dependency census, the Nanoda verdicts per declaration and the OxiLean report. The export itself (47,654,904 bytes) is identified by digest in `evidence/export.sha256` and can be regenerated.

```sh
lake build QCert.Alt16RevCir.MainTheorem                                   # L01, in Lean/
lake env lean4export QCert.Alt16RevCir.MainTheorem -- \
  QCert.Alt16RevCir.MainTheorem.completeR QCert.Alt16RevCir.MainTheorem.soundR > rev.export
rlt-oxi-nanoda-perdecl nanoda.json                                         # L08, config in evidence/
agda --safe --no-default-libraries --library-file=libs \
  Agda/Examples/Groups/Alt16-RevCir/MainTheorem.agda                       # A01
python3 tools/compare.py SUBJECT OUT                                       # S01-S06, S09, N08, N09
```

## Gate

Stopped here. Open decisions for Dan: who runs the independent acceptance, who reads S08, and whether the qudit stage is approved.
