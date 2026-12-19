# E016: do the uncertainty scores predict force and pressure errors?

Status: **exploratory** (stored predictions, reused test split). Code `e015_e016.py`. Values are within-pressure Spearman correlations averaged over 25–150 GPa; 21,840 structures. Intervals: 95%, 400 resamples.

| Model | Target | u | strain | lookup | u beyond strain |
|---|---|---|---|---|---|
| MACE-MP-0 | energy | 0.38 | 0.48 | 0.47 | +0.046 [0.037, 0.055] |
| MACE-MP-0 | force RMSE, all | 0.20 | 0.30 | 0.28 | +0.013 [0.007, 0.020] |
| MACE-MP-0 | force RMSE, non-zero only | 0.42 | 0.42 | 0.37 | +0.052 [0.045, 0.059] |
| MACE-MP-0 | pressure | 0.34 | 0.41 | 0.45 | +0.044 [0.033, 0.053] |
| ORB-v3 | energy | −0.01 | 0.19 | 0.52 | +0.022 [0.014, 0.030] |
| ORB-v3 | **force RMSE** | **0.58** | 0.26 | 0.30 | **+0.327 [0.296, 0.356]** |
| ORB-v3 | pressure | −0.22 | −0.20 | 0.55 | +0.072 [0.049, 0.095] |

## Correction added 2026-12-18 (post hoc, `e014_posthoc2.py`)
At DFT-relaxed geometries the DFT forces are almost zero (median RMS 0.001 eV/Å). The force error is therefore the model's own predicted force: their rank correlation is 1.00 (checked for MACE small; 25,480 structures). **A user can read this quantity directly, so a force uncertainty adds nothing practical here.** Finding 1 below describes what the confidence head encodes, not a useful capability. On unrelaxed OpenCSP structures, the size of the model's forces ranks MACE's force errors at 0.76, against 0.24 for latent distance.

## Findings
1. **ORB-v3's confidence head works for the quantity it was trained on.** It adds +0.33 beyond strain for force errors, in both chemistry classes, and almost nothing for energy errors. Energy and force uncertainty are not interchangeable.
2. **MACE-MP-0's latent distance is not target-specific.** It adds a similar small amount beyond strain for all three targets.
3. **29% of MACE-MP-0's force errors are below 1 meV/Å** because symmetry fixes the forces at zero. Including them lowers every correlation, so results are given both ways.

## Not done
- **Relaxation failure:** only 240 materials have relaxations (E011); too few for a reliable classifier.
- **Transitions and dynamic instability:** need phonons or phase labels; none available here.
- **Full stress tensor:** only its trace (pressure) was analysed here; deviatoric errors are stored but their uncertainty was not studied.
- ORB-v3's negative correlation with pressure error is unexplained.
