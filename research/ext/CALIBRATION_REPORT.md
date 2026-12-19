# E022: calibration under shift

**Exploratory**, on stored predictions (`e022_calibration.py`, `results/E022.json`). Target: 90% intervals for the energy error of MACE-MP-0 medium. Half-widths in eV/atom.

| Calibrated on → applied to | Best and simplest variants | Coverage | Worst subgroup | Median half-width |
|---|---|---|---|---|
| Alexandria → Alexandria | one constant width | 0.899 | 0.549 | 0.98 |
| | per pressure and chemistry | 0.901 | 0.887 | 0.64 |
| | per pressure, scaled by latent distance | 0.897 | 0.864 | 0.39 |
| Alexandria → OpenCSP | one constant width | 0.741 | 0.601 | 0.41 |
| | per pressure and chemistry | **0.543** | 0.216 | 0.21 |
| | per chemistry, scaled by latent distance (best) | 0.827 | 0.752 | 0.50 |
| OpenCSP → new OpenCSP systems | one constant width | 0.931 | 0.844 | 1.19 |
| | missing-element groups, scaled by ensemble | 0.914 | 0.857 | 0.68 |

1. Correct average coverage hides failing subgroups: a single width covers 90% overall but 55% in the worst pressure–chemistry group.
2. Conditioning on pressure and chemistry repairs this within a dataset and makes **transfer worse** (0.54 against 0.74). Finer calibration fits the calibration dataset more closely.
3. No variant reaches 90% on OpenCSP without labels from OpenCSP.
4. With 200 local labels, mean coverage is 0.90 and the 5th percentile over 100 draws is 0.87. With 50 it is 0.83.
5. In a simulated switch of dataset, adaptive conformal inference returns to 0.90; a fixed interval stays at 0.74. This needs a DFT label for every structure, so it monitors and does not save calculations.
6. Intervals with correct coverage are wide (about 0.7–1.2 eV/atom on OpenCSP), too wide for ranking stable phases.

Coverage is guaranteed only under exchangeability. The Alexandria → OpenCSP rows violate it, and no guarantee is claimed there. The transfer rows use Alexandria at ≤ 100 GPa.
