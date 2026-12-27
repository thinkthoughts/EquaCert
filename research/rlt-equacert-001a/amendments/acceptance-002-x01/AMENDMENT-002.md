# RLT-EQUACERT-001A · Amendment 002: approvals, readers and X01

2026-12-27, written and sealed before any X01 run. Every earlier sealed file is unchanged.

## Decisions by Dan Hawkley, 2026-12-27

- The VPS acceptance run of Stage 1 is **approved**.
- **L08b is `BLOCKED`**, a resource limit. This replaces the `UNSUPPORTED` recorded in the Stage 1 report. Stage 1 developer count: 36 PASS, 1 BLOCKED, 1 NOT_RUN.
- **Dan Hawkley** is the named human reader for S08 and S10. He leads this study, so his reading is human and named; it is not outside review.
- **X01 is approved**, under the evidence and inventory rules below.
- The qudit stage remains **not approved**.

## X01

Nanoda, the required second kernel, is given a wider export with nine targets: `soundR`, `completeR`, `presentationR`, `complete₁` to `complete₃`, `presentation₁` to `presentation₃`. Together they carry every clause of Theorem 6.1. X01 is supplementary: its outcome never changes the Stage 1 verdict.

## Evidence preservation

The sealed `accept.sh` has an `extended` stage. Followed by `report`, it would rewrite `RESULT.md`, `results.json` and the archive of the base run. **That stage is withdrawn.** X01 runs only through `x01.sh` here, which

1. starts only when the base run ended in `REPLAY_PASS` or `REPLAY_PASS_WITH_NOTES`, and its archive has the SHA-256 the operator gives;
2. writes only to a new directory outside the base directory, and refuses an existing one;
3. digests every log, status, evidence and result file of the base run before and after, and fails if one was changed, added or removed;
4. produces its own archive and result. The base archive is never opened for writing or replaced.

A repeated X01 run gets a new directory. All attempts are kept and reported.

## Declaration inventory

| Check | Rule | Otherwise |
| --- | --- | --- |
| I1 | names and kinds Nanoda reports = names and kinds in the export, constructors and recursors counted separately, none twice | FAIL |
| I2 | every declaration of the base export is in the X01 export with the same content digest | FAIL, differences listed |
| I3 | declarations added by X01 are listed by name and kind, and the totals add up | FAIL |
| I4 | all nine targets are present as theorems and verified | FAIL |
| I5 | axioms in the export are among `propext`, `Classical.choice`, `Quot.sound` | FAIL |
| I6 | comparison with the developer inventory: same content, same up to binders, or different | noted; `DIFFERENT` holds the result for review |

X01 is `PASS` only if Nanoda verifies every declaration and I1 to I5 hold. Resource limits are `BLOCKED`. No count is predicted here, because none has been measured.

## Order

This amendment is sealed first. The developer X01 run follows, and its inventory is added in a later commit as the reference for I6. The VPS run comes after both.
