# Reproducibility guide

**Hardware used:** Intel Mac, CPU only, 8 GB RAM. ORB-v3 and MatterSim ran on free Kaggle GPUs (v9 work).
**Main environment:** Python 3.11; torch 2.2.2, mace-torch 0.3.12, e3nn 0.4.4, ase 3.30.0, numpy 1.26.4, scipy 1.17.1, scikit-learn 1.9.1, pandas 3.0.6, matplotlib 3.11.2.
**CHGNet environment:** chgnet 0.3.8, torch 2.2.2, numpy 1.26.4, pymatgen 2026.10.24, scikit-learn 1.9.1.
**Document builder:** python-docx, markdown, beautifulsoup4 and Google Chrome.

v9 analyses: see `REPRODUCE.md` in the repository. Extension, from the repository root with `PYTHONPATH=.`:

| Step | Command | Output |
|---|---|---|
| Audit recompute | `python research/ext/audit/independent_recompute.py` | `audit/independent_recompute.json` |
| OpenCSP index and sample | `python research/ext/ocsp_index.py`; `python research/ext/e014_sets.py` | `results/E014_manifest.csv`, `E014_population.json` |
| Label-free inputs | `python research/ext/make_sets.py` | `sets/*.pkl` |
| Scoring (CPU hours, resumable) | `bash research/ext/run_e013.sh`; `bash research/ext/run_e014.sh` | `scores/` |
| E013 | `python -m research.ext.e013_analyse`; `python -m research.ext.e013_posthoc` | `results/E013*.json` |
| E014, E018 | `python -m research.ext.e014_analyse e014`, then `e018` | `results/E014.json`, `E018.json` |
| E015, E016, E017 | `python -m research.ext.e015_e016`; `python -m research.ext.e017` | `results/E015_E016.json`, `E017.json` |
| Independent check of E014, E018 | `python research/ext/audit/check_e014_e018.py` | `audit/check_e014_e018.json` |
| Figures | `python research/ext/make_figures.py` | `figures/` |
| Documents | `python research/ext/build_docs.py SRC.md OUT` | DOCX, PDF |

## Version 11 experiments (E019–E028)

| Step | Command | Output |
|---|---|---|
| **Quick check, no model runs** | `python research/ext/verify_v11.py` | 11 main estimates |
| Numbers printed in the paper | `python research/ext/audit/check_manuscript.py` | comparison of 270 numbers with the result files |
| E019 sample, runs, analysis | `python -m research.ext.e019_sets`; `bash research/ext/run_e019.sh`; `python -m research.ext.e019_analyse` | `results/E019.json` |
| E022 calibration, E023 benchmark | `python -m research.ext.e022_calibration`; `python -m research.ext.e023_benchmark` | `results/E022.json`, `E023.json` |
| Fit and freeze the guards | `python -m research.ext.guard_dev`; `guard_freeze`; `cross_freeze` | `results/guard_*.joblib`, hashes in `guard_frozen.json`, `guard_cross_frozen.json` |
| Samples E021, E024, E025, E026 | `python -m research.ext.omat_index`; `python -m research.ext.v11_sets` | `results/E021_manifest.csv`, `E024_`, `E025_` |
| Model runs (CPU hours, resumable) | `bash research/ext/run_v11.sh`; `bash research/ext/run_v11b.sh` | `scores/` |
| E021, E024, E025, E026 | `python -m research.ext.v11_analyse e021` (then `e024`, `e025`, `e026`); `python -m research.ext.v11_sens` | `results/E021.json` … `E026.json`, `E024_sensitivity.json` |
| E027 | `python -m research.ext.v11_cross`; `python -m research.ext.e019_disagreement` | `results/E027.json`, `E019_disagreement.json` |
| E028 | `python -m research.ext.e028_sets`; `bash research/ext/run_e028.sh`; `python -m research.ext.e028_analyse` | `results/E028.json` |
| Separate checks | `python research/ext/audit/check_e019.py`, `check_v11.py`, `check_v11_cross.py`, `check_e028.py` | `audit/*.json` |
| Figures and text | `python research/ext/make_figures_v11.py`; `manuscript/make_supplement_v11.py`; `manuscript/make_manuscript_v11.py` | `figures/v11_*.png`, `manuscript/v11/` |

## What needs files that are not in the GitHub repository
- The separate checks and all analyses above, except the first two rows, need the raw model outputs (`research/ext/scores`, about 610 MB compressed together with the results) and the structure files (`research/ext/sets`). The outputs will be deposited separately. The structure files are rebuilt by the `*_sets.py` scripts from the public datasets.
- E026, E027 and E028 were rerun from a fresh copy with the stored outputs and gave identical result files, on the same computer. A rerun of the model calculations on another machine has not been done.
