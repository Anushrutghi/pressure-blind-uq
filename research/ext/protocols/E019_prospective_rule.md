# Protocol E019/E020: prospective test of the "missing element, then ensemble" rule

Status: **pre-registered, confirmatory for the rule; same source dataset as E014.** Committed and tagged `protocol-E019` before any model output on these structures exists. It is a test on new structures and new chemical systems of OpenCSP, **not** a test on a third dataset.

**Seen so far:** all E014 results, from which the rule was formed; geometry and DFT labels of the archive (used for sampling only). **Not seen:** any prediction on the new sample.

## Rule (frozen)
1. Flag a structure if it contains an element with fewer than 5 atoms in the 5,000-frame MPtrj latent reference.
2. Rank all flagged structures above all others. Within each group rank by ensemble spread: the standard deviation of energy per atom over MACE-MP-0 small, medium and large.

## Sample
Every chemical system used in E014 (offset, development, test) or present in Alexandria-HP is excluded. One structure per chemical system, 5,000 in all, 500 per pressure bin (0–20 … 80–100 GPa) in each of two strata:
- **U:** chemical system absent from MPtrj. **K:** chemical system present in MPtrj.
Unlike E014, lanthanide content is **not** balanced, so chemistry follows the archive. Seed 20261250.

## Quantities
Energy error of MACE medium after the per-element offsets of E014 (Huber, fitted on the E014 offset set; nothing is refitted). Structures with an element lacking an offset are dropped and counted. B is the mean within-bin Spearman correlation. Ties in top-fraction metrics are broken at random (20 draws, seed 20261252).

**E020, enriched reference.** The latent distance is recomputed with the 5,000 reference frames plus **every** MPtrj frame that contains an under-covered element. This asks whether latent distance still detects noble-gas failures once those elements are covered.

## Primary decisions (5; family-wise 5%, intervals at 1 − 0.05/5; 4,000 bootstrap resamples over structures, which are unique chemical systems; seed 20261251)
| ID | Statement | Supported if |
|---|---|---|
| R1 | Rule beats latent distance in U | lower bound of B(rule) − B(u) > 0 |
| R2 | Rule beats latent distance in K | same, in K |
| R3 | Among unflagged structures (U and K), ensemble spread beats latent distance | lower bound > 0 |
| R4 | The rule finds 80% of the worst 5% per bin with fewer structures than random | upper bound of the share needed < 0.80 |
| R5 | Covering the missing elements lowers the latent distance's correlation in U | lower bound of B(u) − B(u enriched) > 0 |

**The rule counts as validated on OpenCSP only if R1, R2 and R4 are all supported.** A bound on the opposite side is "contradicted"; otherwise "inconclusive".

## Secondary
Rule against ensemble spread alone and against the flag alone; results by class and bin; flagged structures only; worst 1% and errors > 1 eV/atom; least-squares and least-absolute-deviation offsets; model force size for force errors. Compression strain is not computed here (cost; it had no value in E014).
