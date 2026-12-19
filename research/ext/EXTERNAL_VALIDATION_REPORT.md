# E014: external validation on OpenCSP

Status: **pre-registered, confirmatory** (tag `protocol-E014-E018`); frozen analysis run once; point estimates of five decisions reproduced by an independent script written before the results (`audit/check_e014_e018.py`). Everything under "Post hoc" was designed after seeing them.
Data: 5,000 test structures, one per chemical system, none of them in MPtrj or Alexandria-HP; 0–100 GPa; 8–32 atoms; not DFT-relaxed. No failed predictions.

## Primary decisions (family-wise 5% over seven)

| ID | Statement taken from earlier results | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| V1 | Latent distance ranks energy errors weakly (< 0.30) for non-lanthanides | 0.38 [0.33, 0.43] | **contradicted** |
| V2 | Strain beats latent distance for non-lanthanides | −0.44 [−0.52, −0.35] | **contradicted** |
| V3 | Latent distance beats model strain for lanthanides | −0.40 [−0.48, −0.32] (strain − u) | supported |
| V4 | Latent distance adds meaningfully beyond strain | +0.33 [0.28, 0.38] | supported |
| V5 | Strain beats latent distance for force errors | −0.22 [−0.27, −0.16] | **contradicted** |
| V6 | Latent distance catches more of the worst 1% than strain | −0.06 [−0.18, +0.02] | inconclusive; **test uninformative** (see Post hoc 8) |
| V7 | Ensemble spread beats latent distance | −0.15 [−0.20, −0.10] | **contradicted** |

Four of seven statements are contradicted, including the main claim of v9. The result does not depend on how reference offsets were fitted (four estimators: u 0.31–0.36, strain −0.05 to 0.00), and force errors, which need no alignment, show the same order.

## Post hoc: why?

**1. Noble gases.** 25% of test structures contain He, Ne, Ar or Kr, which have fewer than five atoms in the latent reference and therefore get infinite uncertainty. Their median error is 0.56 eV/atom, against 0.18 for the rest. A flag for these elements alone reaches 0.39, as good as the full latent distance (0.36). Requiring chemical systems absent from MPtrj over-selected them.

**2. Without them (3,743 structures):**

| Signal | All | Non-lanthanide | Lanthanide |
|---|---|---|---|
| Latent distance | 0.14 [0.11, 0.18] | 0.13 [0.08, 0.18] | 0.15 [0.10, 0.19] |
| Model strain | 0.10 | 0.13 | 0.05 |
| Ensemble spread | **0.31** | ≈ 0.33 | ≈ 0.29 |
| Ensemble − latent | +0.17 [0.13, 0.20] | +0.19 [0.14, 0.25] | +0.15 [0.10, 0.19] |

Latent distance is again weak and the ensemble again best. **Strain does not recover**: its advantage on Alexandria does not transfer.

Beyond strain, the ensemble adds +0.24 [0.21, 0.27] and latent distance +0.10 [0.07, 0.13]. Once strain and the ensemble are known, latent distance adds nothing (+0.002).

**3. Not caused by unseen chemistry alone.** On Alexandria, strain works as well for chemical systems absent from MPtrj (0.42 N, 0.46 L) as for those present (0.52, 0.52).

**4. Not explained by residual forces.** Strain fails in every quartile of DFT force, including the nearly relaxed one (−0.10).

**5. Likely but untested explanation.** On Alexandria the same relaxed material is compressed step by step, and errors are dominated by compression. OpenCSP structures come from random search, and their errors are already large at low pressure (median 0.13 eV/atom at 0–20 GPa), from chemistry, structure and reference differences. Pressure itself ranks errors at only 0.32 over the whole range.

**6. A composition lookup with labels** reaches 0.45, above every uncertainty score. Latent distance adds +0.03 to it.

**7. A trivial force baseline.** The size of the model's own predicted forces ranks force errors at 0.76, against 0.24 for latent distance.

**8. A flaw in V6 and in the pre-specified budget curves.** The frozen code gives tied scores their average rank. With 25% of structures tied at infinity, none of them enters the top decile, so V6 could not succeed. With random tie-breaking (`e014_posthoc4.py`), share of failures in the top 10%:

| Failures | Events | Latent distance | Model strain | Ensemble spread |
|---|---|---|---|---|
| Worst 1% per bin | 50 | 6% | 6% | **42%** |
| Worst 1%, no noble gases | 39 | 38% | 8% | **41%** |
| Worst 5% per bin | 250 | 17% | 7% | **26%** |

Chance is 10%. The v9 result that latent distance catches 96% of catastrophic errors does **not** transfer. Only 12% of the worst 1% contain a noble gas.

## Calibration
90% intervals calibrated on Alexandria covered 70–90% when scaled by latent distance and 26–78% at constant width. They do not transfer, as already found between DFT references.

## Limits
- Energy errors contain a reference difference (ABACUS, no spin, no U, against VASP). Out-of-sample alignment residual at ≤ 10 GPa: median 122 meV/atom, which includes the model's own error.
- V3 and V4 owe most of their size to noble gases. Without them, V3 shrinks from −0.40 to −0.09 [−0.15, −0.04] and V4 from +0.33 to +0.10 [0.07, 0.13].
- Only MPtrj-trained models. One structure type (random search). 94 of 7,000 strain solutions hit the volume limit.
