# 8. Uncertainty benchmark and catastrophic failures

## 8.1 Comparison on data already used (exploratory)

**Table 8.** Signals for the energy error of MACE-MP-0 medium on OpenCSP (E023). Correlations are within-bin Spearman values for structures without a missing element (3,743 in sample 1; 4,328 in sample 2). Recall is the share of errors above 1 eV/atom found among the 10% of those structures with the highest signal.

| Signal | Sample 1: correlation | Recall | Sample 2: correlation | Recall |
|---|---|---|---|---|
| **Cross-model disagreement, MACE against CHGNet** | **0.53 [0.51, 0.56]** | **0.74** | **0.55 [0.53, 0.58]** | **0.86** |
| Ensemble spread, three MACE models | 0.31 [0.28, 0.34] | 0.29 | 0.32 [0.30, 0.36] | 0.41 |
| Pressure spread | 0.21 | 0.26 | 0.26 | 0.36 |
| Latent distance, mean over atoms | 0.17 | 0.24 | 0.25 | 0.29 |
| Latent distance, maximum | 0.14 | 0.24 | 0.21 | 0.27 |
| Mahalanobis distance, maximum | – | – | 0.23 | 0.26 |
| Force disagreement, largest atom | 0.13 | 0.22 | 0.20 | 0.34 |
| Force disagreement, mean over atoms | 0.14 | 0.22 | 0.20 | 0.35 |
| Model force size | 0.13 | 0.25 | 0.13 | 0.29 |
| Model pressure | 0.03 | 0.32 | 0.08 | 0.33 |

- **Disagreement between architectures is far ahead.** The value on sample 1 was found in exploration. CHGNet was run on sample 2 only after a prediction had been fixed (Section 9.4). Disagreement also leads on Alexandria (0.67 against 0.52 for the ensemble, all compressed test structures). Its correlation on sample 1 rises with pressure from 0.42 at 0–20 GPa to 0.62 at 80–100 GPa.
- **A likely reason is that the MACE models share errors.** The signed error of MACE medium correlates at 0.52 and 0.49 with those of MACE small and large, and at 0.38 with that of CHGNet.
- **Local atomic uncertainty did not help for energies.** The largest force disagreement on any atom was no better than the mean over atoms.
- **A statistically refined distance did not help much.** A per-element Mahalanobis distance was close to the five-neighbour distance.

## 8.2 Chemical stress test (exploratory)

**Table 9.** Samples 1 and 2 of OpenCSP together (10,000 structures; groups overlap). Signals as within-bin correlation.

| Group | Structures | Median error (eV/atom) | Severe errors | Latent distance | Ensemble spread |
|---|---|---|---|---|---|
| All | 10,000 | 0.21 | 10.9% | 0.35 | 0.23 |
| No missing element | 8,071 | 0.17 | 7.0% | 0.18 | 0.32 |
| Missing element | 1,929 | 0.55 | 27.5% | none (all infinite) | 0.02 |
| Noble gas | 2,388 | 0.61 | 31.7% | −0.23 | 0.10 |
| Lanthanide | 3,882 | 0.22 | 11.1% | 0.33 | 0.24 |
| Transition metal | 6,995 | 0.20 | 10.3% | 0.35 | 0.25 |
| Oxide or halide | 3,055 | 0.20 | 9.0% | 0.26 | 0.27 |

Structures with a missing element fail about four times as often as the others, and inside that group latent distance and ensemble spread say nothing about which ones fail. Almost all structures are ternary (9,653), so the data cannot answer how reliability changes from elemental to multicomponent systems.

## 8.3 A fixed budget: 100 of 1,000 structures (exploratory)

**Table 10.** Means over 200 random pools of 1,000 structures from sample 2, each with about 90 severe errors.

| Selected by | Severe errors found | Large errors left (> 0.5 eV/atom) | Mean error left (eV/atom) |
|---|---|---|---|
| Random | 8.9 | 21.2% | 0.38 |
| Model pressure | 18.2 | 18.9% | 0.34 |
| Force disagreement, largest atom | 20.7 | 18.6% | 0.33 |
| Ensemble spread | 24.8 | 18.3% | 0.32 |
| Latent distance | 27.2 | 17.7% | 0.34 |
| Missing element, then ensemble spread | 27.2 | 17.5% | 0.34 |

Every signal beats random choice by a factor of two to three. None makes the remaining 900 predictions safe: more than one in six is still wrong by over 0.5 eV/atom.
