# RLT-EQUACERT-001A · Amendment 001

2026-12-27, before any Stage 1 control was run. The sealed files are unchanged.

## Approval

Dan Hawkley, 2026-12-27: setup and the four-bit stage are approved, with Nanoda **required** and OxiLean **attempted**. The qudit stage is not approved by this. Subject stays at `8636c25b2385105b7d54b54c5a6dae5416beee7f`.

## Tools registered

| Tool | Identity | SHA-256 of what is executed |
| --- | --- | --- |
| Agda 2.8.0 | release archive `824081b8dcbe431289a50ac6bd83e451f390c51c3884ac7a8c4a5c0df2632faf` | `d4be55933c4120006c67b110f1db6c46f86ba6ad444fa7048a0fe95ad8f1a3af` |
| Lean 4.30.0, commit `d024af099ca4bf2c86f649261ebf59565dc8c622` | release archive `4dad74141c2c119ca1aa626656be83b8e14238afba97271fd7bf1eb3f081b319` | `lean` `3e0d0d3d801675359f2d4cf9815bfdb417b20b92fdd9d48b3b14c95bbae28bbf`; `leanchecker` `a5dee58809b83a540407e49c727771ba2ba13518e07573d1b6577ecdb8198735` |
| lean4export | tag v4.30.0, `a3e35a584f59b390667db7269cd37fca8575e4bf` | `8e763913b03762488571a93ced6ec1a4e04f7d8eebbe40bd1215ba41a6bd4449` |
| Nanoda, variant `pinned` | nanoda_lib `7aa17cf6d5aca6a298db935f5a317076db2d1e25`, recipe of RLT-RV `5b8a95e3541be478cee18e3a52305681daa41641`, Rust 1.97.0 | `693e601e28147e7f2c4a3652c77a67381c3a9c30242af2a238fd47a73ac8c3ef` |
| OxiLean 0.1.7 | source `906967a92fe89636fbf6c03b4baba748c0d30345`, `rlt-oxi-001/baseline.sh`, tests skipped | `3da2217d5472811c74afec93ec96cdeb7ccf73b89cc7724da4276a2d58f6ce7f` |

Libraries: agda-stdlib `2a5a0dec0a3cb5c87468ce101388a513d39dbf10` and EucDomain `948db98b7786196defa0e8c3851ce9ba2115684d`, both fresh clones without interface files. Mathlib comes from its public cache: 325 modules, reported by the cache tool as decompressed.

## Notes and limits

- The publishers' own digests for the Agda and Lean archives could not be read from here, so the digests above are measured, not confirmed against the publisher.
- The accepted RLT exporter pin, `0b77e12952ad39077d80d8bd6b66d601f225c321`, targets another Lean version. The tag for Lean 4.30.0 is used instead. This pairing with Nanoda and OxiLean has no earlier RLT acceptance.
- The OxiLean digest differs from those in earlier RLT records, although the source and recipe are the same. It is identified by source and recipe only, and its result is supplementary.
- The checkers are run directly. RLT-RV and SDK adapters are not used, because of open findings on them.
- Mathlib's compiled files are trusted input for the Lean build. The second kernel rechecks the exported closure, Mathlib declarations included.
- The cache tool reported one of 326 files missing. If Lake must build it, the log will show it.

## Amended rules

- **L08.** Nanoda must accept the export of `completeR` and `soundR`. `UNSUPPORTED` or `BLOCKED` leaves Stage 1 `INCOMPLETE`.
- **L08b, added.** OxiLean is given the same exports, as an attempt. No outcome changes the Stage 1 result, and every outcome is reported. A reported rejection is examined before it is called one, because of the known fuel finding OXI-001-F1.
- **S01 to S06.** The two transcriptions are made by two programs that read the rule text of the Agda and of the Lean source. Gate semantics are written by hand from each source. Both are committed before the comparison program is run.
- **S08** needs a human reader and stays `NOT_RUN` in the developer run.
- **Machine.** This workspace: 2 cores, 7.8 GiB RAM, no swap. The Agda heap is capped at 6 GiB.

The result of this run is a developer result. Independent acceptance is separate.
