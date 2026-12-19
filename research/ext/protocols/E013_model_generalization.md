# Protocol E013: do the MACE-MP-0 medium findings hold for other models and for a true ensemble?

Status: **pre-registered exploratory.** Committed and tagged `protocol-E013` before any of the new models is run on a test-split structure.

**Disclosed prior knowledge.** All v9 results, including MACE-MP-0 medium and the strain results on these same structures. CHGNet was run on 140 validation structures in a feasibility study. The test split has been reused many times, but no output of MACE small, MACE large or CHGNet on it exists. The labels are not new; the models are.

## Models and uncertainty types
| Model | Training data | Uncertainty | Type |
|---|---|---|---|
| CHGNet 0.3.0 | MPtrj | latent distance, own atom features | constructed |
| MACE-MP-0 small (L0) | MPtrj | latent distance, own descriptors | constructed |
| MACE ensemble {small, medium, large} | MPtrj | standard deviation of energy per atom; prediction = ensemble mean | independently trained networks, different sizes, same data |

- Latent distance: same definition, 5,000 MPtrj frames, seed and k = 5 as the frozen medium score. No tuning.
- None of these is a *native* uncertainty head. All share MPtrj, so this tests architecture and uncertainty type, **not** training-data diversity.
- Three members is a small ensemble; its standard deviation is noisy.
- MACE large gets no latent distance (compute).

## Population
Alexandria v6 test split, 25–150 GPa: 3,640 materials, 3,193 chemical systems. Classes: N (no La–Lu), L (contains La–Lu). 0 GPa is reported apart, since strain is zero there.

## Quantities
- e = |E_pred − E_DFT| / atom. S = 1 − V(P)/V(0), DFT volumes.
- B(x) = mean over the six pressures of the within-pressure Spearman correlation of x with e.
- Increment of u beyond S: gain in B when rank(u) is added to rank(S) in a linear model of rank(e), fitted within pressure by 5-fold cross-fitting grouped by chemical system (seed 20261231).

## Primary decisions (9; family-wise 5%, so each interval is 1 − 0.05/9 two-sided)
- D1–D6: B(S) − B(u) for each of the three models in N and in L. "Strain better" if the interval is above 0, "uncertainty better" if below 0, else inconclusive.
- D7–D9: increment of u beyond S, all structures, for each model. "Meaningful" if the interval is above 0 **and** the estimate is ≥ 0.05; "small" if above 0 but < 0.05; else not established.

Bootstrap: 4,000 resamples of chemical systems; cross-fitted predictions are held fixed, so intervals are conditional on the fits.

## Secondary (no decisions)
Per-pressure B; MAE; recall and precision–recall of the worst 1% and of errors > 10 eV/atom; force-error ranking; the same quantities for MACE medium for comparison; correlation between u of different models.

## Interpretation rule
Agreement across models supports generalisation **among MPtrj-trained models** only. Any disagreement is reported as a limit on the v9 conclusions.
