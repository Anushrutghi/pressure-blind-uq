# Verification kit for version 11

For a checker who did not work on this study. Expected time: 1 to 2 hours. Please report disagreements as well as agreements.

## A. Rerun the numbers (5 minutes)
In a copy of https://github.com/Anushrutghi/pressure-blind-uq, with Python 3.11 or later:

    pip install numpy pandas scipy pyarrow
    PYTHONPATH=. python research/ext/verify_v11.py
    python research/ext/audit/check_manuscript.py

This shows that the paper matches the stored results. It does not show that the model runs or the method are right.

## B. Recompute four results with your own code (about 1 hour)
Use `E027_E025_rows.parquet`, `E027_E024_rows.parquet` and `E028_rows.parquet` in `research/ext/results/`. Keep rows with `set == "test"`. Columns: `e` error (eV/atom), `ens` ensemble spread, `het` cross-model disagreement, `cross0.5` acceptance score, `bin` pressure bin.

1. Share of errors above 1 eV/atom among the 10% of E025 structures with the highest `het`, and with the highest `ens`. Expected: 0.52 and 0.24.
2. The same for E024 with the 95th percentile of `e` as the threshold. Expected: 0.52 and 0.41.
3. Mean over `bin` of the Spearman correlation of `het` with `e` in E028. Expected: 0.57.
4. Acceptance in E028. On rows with `set == "cal"`, apply Eq. 7 with the 8% limit, starting at 10% in steps of 5%. Then count accepted test structures and their errors above 0.5 eV/atom. Expected: 1,817 and 88.

## C. Check the definitions (30 minutes)
Compare Eqs. 1–7 in Section 3.6 with the code:

- Eq. 1, offsets and error: `offs` and `apply` in `v11_analyse.py`, `fit_offsets` in `e014_analyse.py`
- Eq. 2, latent distance: `score.py`
- Eq. 3, ensemble spread and force disagreement: `guard_common.py`
- Eq. 4, cross-model disagreement: `disagreement` in `cross_freeze.py`
- Eqs. 5 and 6, ranking and recall: `B` and `rec` in `e028_analyse.py`
- Eq. 7, acceptance: `accept` in `e028_analyse.py`

## D. Questions of judgement
1. Is it fair to remove per-element offsets before computing errors?
2. Are 0.5 and 1 eV/atom sensible thresholds for this purpose?
3. Do the abstract and conclusion claim more than Tables 13 and 14 show?
4. Is important prior work missing?

## Sign-off
Name and affiliation:
Relation to the author:
Parts completed (A, B, C, D):
Differences found:
Date:
