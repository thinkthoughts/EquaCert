# X01 · Declaration inventory, developer run

2026-12-27, after Amendment 002 was sealed at `8e29e3e619f7`. Developer result, awaiting the VPS run.

**X01 PASS.** Nanoda verifies all 11,613 declarations, the nine targets included, in 137 s. Export `c6992ae2…2684a`, 50,606,218 bytes.

| | Base export (L08) | Added by X01 | X01 export |
| --- | --- | --- | --- |
| Theorems | 5,973 | 331 | 6,304 |
| Definitions | 4,011 | 153 | 4,164 |
| Inductive types | 327 | 5 | 332 |
| Quotient | 4 | 0 | 4 |
| Axioms | 3 | 0 | 3 |
| Opaque | 2 | 0 | 2 |
| **Native records** | **10,320** | **489** | **10,809** |
| Constructors | 462 | 8 | 470 |
| Recursors | 329 | 5 | 334 |
| **Declarations Nanoda reports** | **11,111** | **502** | **11,613** |

All 10,320 base records recur with equal content. No axiom is added. Every added name is in [x01-added.tsv](reference/x01-added.tsv).

With this, every clause of Theorem 6.1 has been checked by a second Lean kernel in the developer run: soundness, completeness at widths 1 to 4, and the four presentations. The limits stay: the Lean text is a translation of the Agda text, S08 is a human reading, and semantic equivalence between the systems is `NOT_ESTABLISHED`.

The run used a stand-in base directory made from the sealed Stage 1 export and logs. The runner refused a wrong archive digest, an output inside the base and an existing output. The evaluator classed six altered results as intended. OxiLean was not given this export.

## On the VPS, after the base run

```sh
research/rlt-equacert-001a/amendments/acceptance-002-x01/x01.sh ~/equacert-acc BASE_ARCHIVE_SHA256 ~/equacert-x01
```

`BASE_ARCHIVE_SHA256` is the digest `accept.sh` printed last. Return `~/equacert-x01/rlt-equacert-001a-x01.tar.gz` beside the base archive.
