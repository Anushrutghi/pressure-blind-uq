# Research changelog: version 9 to version 10

v9 files are unchanged in `paper/`. The text was rewritten because its central claim failed an external test.

## Claims
| v9 claim | v10 | Reason |
|---|---|---|
| Strain is the better warning for non-lanthanide compounds | **Restricted to Alexandria** | Contradicted on OpenCSP (E014, V2) |
| Uncertainty is weak for non-lanthanide compounds | Restated: weak within covered chemistry; strong only through missing elements | V1 contradicted; explained post hoc |
| Uncertainty is the better warning for lanthanide compounds | **Withdrawn** | E018: strain better with 1,777 materials |
| Uncertainty catches 96% of catastrophic errors | **Restricted** to MACE medium on Alexandria | 6% of the worst 1% on OpenCSP; weaker for MACE small and CHGNet |
| Uncertainty adds little beyond strain | **Restricted** to latent distance on Alexandria | Ensemble adds +0.10 (E013); V4 |
| Lanthanide rise depends on the alignment estimator | **Removed** | E017: offsets fitted to labels, not model errors |
| ORB-v3's head ranks force errors well | Kept, with a caveat | Force error equals the model's own force at relaxed geometries |
| Calibration does not transfer across references | Kept and extended | Also fails on OpenCSP |
| – | **New:** the ranking of signals depends on the dataset | E014 |
| – | **New (post hoc):** missing-element flag, then ensemble spread | E014 diagnostics |

## Additions
E013–E018; three more potentials and an ensemble; an external dataset; a label-free strain measure; budget curves at several severities; independent checks; new title, abstract, figures and tables; references 28–30.

## Moved to the Supplementary Information
Detection gain of C, compression novelty, pooled and transfer calibration, cross-model deviation, shared error, polymorph ordering and error decomposition. They are still part of the record, including the negative ones.

## Errors found and corrected on the way
- E013: one scoring lane restarted after a missing package, before any output.
- E015/E016: script crashed on a missing column, fixed before any output.
- E014: V6 and the pre-specified budget curves are distorted by tied infinite scores. Disclosed; repaired version labelled post hoc.
- E014 second post hoc script: first run crashed before writing output (wrong field name).
- The audit's first statement that E010 raw outputs were uncommitted was wrong; they are archived.
