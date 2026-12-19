# Pre-registration: E004 (H2) — calibration transfer to unseen pressures

Written 2026-12-17 after the development run (`research/results/E004_extrap_dev.json`, validation only) and BEFORE any test-split evaluation of E004. Committed and tagged `protocol-v7-E004` before `python -m pbu.e004_extrap final` is run.

## Question
Can a normalised split-conformal interval for |ΔE|, calibrated only on structures at P ≤ 100 GPa, keep 90% coverage at the unseen pressures 125 and 150 GPa?

## Frozen procedure (code: pbu/e004_extrap.py at the tagged commit)
- Scale s(x) fitted on the calibration split at P ≤ 100 GPa (OLS on log|ΔE|).
- Conformal quantile on the validation split at P ≤ 100 GPa (structure-level, α = 0.10).
- Evaluation on the test split at 125 and 150 GPa ("unseen"); 0–100 GPa reported for reference.

## Method selection (fixed from the development run, by a rule stated here)
Rule: per model, the scale with the lowest unseen interval score in development among those with development unseen coverage ≥ 0.80.
- MACE-MP-0 → `dev_feat` (dev: coverage 0.881, IS 4,098 meV/atom).
- ORB-v3 → `dev` (dev: coverage 0.838, IS 466 meV/atom).

Comparators (all reported): `const`, `iso_u` (revision-2 pooled method), `nearest_bin` (Mondrian at 100 GPa applied to unseen pressures), `lin_P`.

## Success criteria for H2 (per model, test, unseen pressures pooled)
1. Coverage of the selected method ≥ 0.85; and
2. Its mean interval score is lower than both `nearest_bin` and `lin_P`.

H2 is supported for a model only if both hold; partially supported if only one holds; otherwise not supported. Results are reported whatever they are.

## Known caveats (stated before the result)
- Development used P_fit = 75 GPa; the final uses 100 GPa, so the extrapolation distance differs (25–50 vs 25–75 GPa).
- `dev` uses the other scored model's prediction (MACE ↔ ORB), so the method needs two models; the judge models were trained on partly Alexandria-derived data (ORB-v3), which may help.
- The test split has been used for other exploratory analyses; E004 itself has never been evaluated on it.
