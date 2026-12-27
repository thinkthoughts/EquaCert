# RLT-EQUACERT-001A · Reconciliation before acceptance

2026-12-27. Prepared by Claude for Dan Hawkley. The sealed Stage 1 files are unchanged; corrections to them are stated here.

## 1. The OxiLean digest

**Cause: the C runtime of the machine that links it.** Rust adds a few small object files from the system's C library and GCC. Source, lockfile and Rust version were equal throughout.

| SHA-256 | Where recorded | Rebuilt today |
| --- | --- | --- |
| `47b474c3…4757575` | VPS, accepted under O1 and O2 | **yes**, with Ubuntu 22.04's current packages |
| `3da2217d…58f6ce7f` | this study; RLT-OXI-003 developer runs | yes, four builds on Ubuntu 24.04, at two paths, with and without path remapping |
| `ae23a89f…e9a3443` | VPS, 2026-12-14 | **no**; older packages are the likely reason, but they are gone from the Ubuntu archive, so this is not shown |

Nanoda has the same history: `ddd38910…` (accepted under O2) was rebuilt with the 22.04 packages, and `693e601e…` is the 24.04 build.

**The two OxiLean builds agree.** On the Stage 1 export, the accepted binary and the developer's give equal reports, time and path aside, at both budgets tried.

*Correction to Amendment 001.* It says the digest differs from earlier RLT records. It differs from the VPS records only; RLT-OXI-003 already lists `3da2217d…`.

## 2. Declaration counts

One export, SHA-256 `ab2d6f20…52908cc610`, 923,325 lines.

| | Count |
| --- | --- |
| Records OxiLean judges: 5,973 theorems, 4,011 definitions, 327 inductive types, 4 quotient, 3 axioms, 2 opaque | **10,320** |
| Constructors, stored inside the inductive records | 462 |
| Recursors, stored there too | 329 |
| Declarations Nanoda reports | **11,111** |

10,320 + 462 + 329 = 11,111. Compared name by name, Nanoda's list contains all of OxiLean's, and the 791 extra names are exactly these constructors and recursors. OxiLean judges them with their type and gives one verdict.

Of the shared 10,320, both verify 10,306. Nanoda verifies the other 14; OxiLean stops on them. **No declaration has opposite verdicts.**

## 3. Missing feature or exhausted resource

OxiLean prints `unsupported` for both. The registration separates them: exhausted resources are `BLOCKED`, a missing feature is `UNSUPPORTED`.

| Reason OxiLean gives | Count | Registered outcome |
| --- | --- | --- |
| `resource limit exceeded: per-declaration clone-fuel budget` | 1: `Ω_sem._proof_1_1` | `BLOCKED` |
| `dependency on an unsupported declaration` | 13, `completeR` among them, all resting on that one | `BLOCKED`, not reached |
| a feature it lacks | **0** | `UNSUPPORTED` |

The budget is what moves. At the default budget (2^24) there are 4 such stops and 1,775 dependents; at `--limits corpus` (2^26) one stop and 13 dependents. An attempt at 2^34 met its 575 s limit. Whether that last lemma would pass with enough resources is unknown.

**Correction to the Stage 1 report.** L08b was recorded as `UNSUPPORTED`. By the registered rule it is **`BLOCKED`**. The count becomes 36 PASS, 1 BLOCKED, 1 NOT_RUN. The Stage 1 result does not depend on L08b.

## 4. Two omissions in the Stage 1 report

- **Options.** OxiLean ran with `--limits corpus`. The report does not say so. The acceptance run also sets `--decl-timeout none`, so that a slower machine cannot change the outcome; rehearsed here, it gives the same 10,306 and 14.
- **Reach of the second kernel.** Nanoda's export has two targets, `soundR` and `completeR` (width 4). `complete₁` to `complete₃` and all four presentations are checked by Lean, its replay tool and, except for `presentation₁` to `presentation₃`, our probes. The report's sentence "a second Lean kernel agrees" must be read with that limit. Control X01 in this handoff would extend the export. It is supplementary, has not been run, and needs Dan's approval.

## 5. If the VPS export has another digest

Earlier RLT exports differed between machines for an unknown reason. `tools/canon_export.py` therefore hashes each declaration by content, whatever the record order.

| State | Meaning | Effect |
| --- | --- | --- |
| `SAME_BYTES` | equal files | none |
| `SAME_DECLARATIONS` | equal content, other order | noted |
| `SAME_UP_TO_BINDERS` | only binder names, styles or hints differ | noted |
| `DIFFERENT` | a type or a proof differs | result held; the differing names are listed |

Tested here: renumbering all of the roughly 850,000 expression records leaves both digests equal, renaming one binder changes only the full one, and changing one argument changes both.

Build data: [reference/builds.json](reference/builds.json). OxiLean reports: `reference/oxilean-*.json`.
