# RLT-EQUACERT-001A Stage 1 · Independent acceptance handoff

2026-12-27 · for Dan Hawkley's server · **sealed, not yet run there**

This repeats the approved four-bit stage on another machine. It adds no research stage. The subject stays at EquaCert `8636c25b2385105b7d54b54c5a6dae5416beee7f`; the developer evidence in `stage1/` is unchanged. Read [RECONCILIATION.md](RECONCILIATION.md) first: it corrects one recorded outcome.

## Before you start

- An ordinary account, not root, and `tmux`.
- 15 GB free disk; about 8 GB of memory, since Agda may use 6.
- `git curl python3 gcc rustup tar xz zstd`, and Rust 1.97.0: `rustup toolchain install 1.97.0 --profile minimal`.
- Access to GitHub, Zenodo, crates.io and Mathlib's download cache.

## Run

```sh
git clone --branch rlt-equacert-001a https://github.com/thinkthoughts/EquaCert ~/equacert-acceptance
cd ~/equacert-acceptance
git checkout --detach HANDOFF_COMMIT        # the commit given to you with this handoff
tmux new -s equacert
research/rlt-equacert-001a/amendments/acceptance-001/accept.sh ~/equacert-acc all
```

Allow several hours. The Lean build is the long part: the developer run found one Mathlib file missing from the cache, and 917 modules were rebuilt. If something is interrupted, run the same command again; finished steps are kept. To repeat one step on purpose, delete `~/equacert-acc/status/ID`.

By default both kernels are built fresh. To use the accepted installations instead, set `NANODA_BIN` and `OXILEAN_BIN` to their paths.

## Expected

| | Expected | If not |
| --- | --- | --- |
| Machine-checked controls | 35 PASS | see the rules below |
| Nanoda (required) | every declaration verified, 11,111 if the export matches | anything else stops acceptance |
| OxiLean (attempted) | 10,306 verified, 14 stopped, 0 rejected: **`BLOCKED`** | noted; a rejection goes to review |
| Export | `SAME_BYTES`, `ab2d6f20…` | see section 5 of the reconciliation |
| Nanoda binary | `ddd38910…` on updated Ubuntu 22.04 | noted; identity then rests on source and recipe |
| OxiLean binary | `47b474c3…` on updated Ubuntu 22.04 | the same |
| S08, S10 | `NOT_RUN` | filled in by a person |

Values are fixed in [expected.json](expected.json) and applied by `tools/evaluate.py`.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| `REPLAY_PASS` | all 35 pass, binaries known, export matches in content |
| `REPLAY_PASS_WITH_NOTES` | the same, with a listed difference that affects no required control |
| `HELD_EXPORT_DIFFERS` | everything passes, but this machine's export differs in content; compare first |
| `INCOMPLETE` | something was `BLOCKED` or `NOT_RUN` |
| `REJECTED_PENDING_REVIEW` | a control failed, or OxiLean rejected a declaration |

These are the script's words. **Acceptance is Dan's decision**, and S08 stays open until a named person has answered it. Outcomes are never edited to fit. A possible fault in EquaCert goes to Dan privately first.

## Return

`~/equacert-acc/rlt-equacert-001a-acceptance.tar.gz` and its printed SHA-256. It holds logs, exit codes, verdicts and package versions. `logs/host.log` contains the kernel version and disk path but no host name; other logs contain your home directory's path. Add the completed [S08-CHECKLIST.md](S08-CHECKLIST.md) when it is ready; it can follow later.

## What this run can and cannot show

It is independent in **machine, operating system, builds and operator**. It is not independent in authorship: Claude wrote the developer run, this script and its evaluator. S08 and any outside reviewer supply that. Agda has no second checker here, and semantic equivalence between the systems stays `NOT_ESTABLISHED` whatever passes.

## Outside this handoff

- **X01**, supplementary: a wider Nanoda export with `complete₁` to `complete₃` and all four presentations. Registered here, never run. After approval: `RLT_APPROVE_X01=yes accept.sh ~/equacert-acc extended report`.
- The qudit stage and 001B are not approved.

## Rehearsal

Run here on 2026-12-27 as an ordinary user on Ubuntu 24.04, from downloads to the result archive: 35 PASS, L08b `BLOCKED`, S08 and S10 `NOT_RUN` ([result](reference/rehearsal-results.json)). It is a test of the script, **not an acceptance run**.

Three limits: compiled Lean files from the developer run were put in place, so the long Lean build was not repeated; Ubuntu 22.04 and Python 3.10 were not tried as a whole, though the scripts are checked for Python 3.8 syntax; X01 was not run. After the rehearsal only the verdict names changed. The evaluator was then given 11 altered results, such as a rejected declaration, a hidden `sorryAx`, a killed kernel and a changed export, and classed each as intended.

## Decisions for Dan

1. Approve this run.
2. Confirm the correction of L08b from `UNSUPPORTED` to `BLOCKED`.
3. Name the S08 reader.
4. X01: yes or no.
