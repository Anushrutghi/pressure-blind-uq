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

## What cannot be reproduced from the public release today
- Per-structure predictions (`results/singlepoints`, 253 MB; `results/latent_kaggle`, 280 MB; `research/ext/scores`, 483 MB) are git-ignored. **They must be deposited, for example on Zenodo.** Otherwise they have to be regenerated, with a GPU for ORB-v3 and MatterSim.
- The extension branch `research-extension` has not been pushed.
- A rerun in a clean environment has not been done.
