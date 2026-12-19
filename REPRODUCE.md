# Reproducing the results

Hardware used: Intel Mac (CPU only, 8 GB RAM) and free Kaggle T4 GPUs (ORB-v3, MatterSim single points). Nothing requires paid compute.

## Environment
- Python 3.11, main environment: `requirements.txt` (torch 2.2.2, mace-torch 0.3.12).
- CHGNet feasibility only: `research/requirements_lock_chgnet.txt` (separate venv; chgnet 0.3.8).
- Install: `uv venv .venv --python 3.11 && uv pip install --python .venv/bin/python -r requirements.txt`.

## Models and checkpoints (as logged in `registry/runs.jsonl`)
| Model | Package / version | Checkpoint |
|---|---|---|
| MACE-MP-0 medium | mace-torch 0.3.12, float64 | `20231203mace128L1_epoch199model` (SHA-256 prefix 01bfe22100139f42) |
| ORB-v3 conservative-inf-omat | orb-models v0.7.0, float32-highest | `orb_v3_conservative_inf_omat` |
| MatterSim v1 5M | mattersim 1.2.5 (calibration) / 1.2.3 (test) | `MatterSim-v1.0.0-5M.pth` |
| CHGNet (feasibility only) | chgnet 0.3.8 | `0.3.0` (412,525 parameters) |

## Data provenance
- Alexandria PBE high-pressure benchmark (Loew et al., CC-BY-4.0) → `data/processed/alex_pressure_records.pkl` via `pbu/data.py`.
- WBM-MatPES high-pressure sets (De Breuck et al.) → `pbu/wbm_external.py`.
- MPtrj (latent/δ reference, 200k/5k sampled frames, seeds in code), OMat24 AIMD validation subsets (ORB δ reference).
- Splits: `pbu/splits.py` (chemical-system grouped, 40/20/40, fixed seed); assignment hash in the registry.

## Protocols
- `protocol-v6` (git tag): confirmatory analyses. `baseline-freeze`: frozen baselines and C coefficients (`freeze.json`).
- `protocol-v7-E004` (git tag): `research/protocol/PROTOCOL_v7_E004.md`.
- Draft, not frozen: `research/protocol/PROTOCOL_v7_E008_CHGNet_DRAFT.md`.

## Commands (set `PBU_LATENT_DIR=latent_kaggle PYTHONPATH=.`)
| Result | Command | Output |
|---|---|---|
| Single points | `python -m pbu.run_singlepoints --model <name> --split calibration|validation|test` (MACE on CPU; ORB/MatterSim via the Kaggle scripts recorded in the registry) | `results/stage2/*.parquet` (per-structure predictions and scores) |
| Gate, R1, R2, S5 | `python -m pbu.stage1_gate`; `python -m pbu.stage2 select|freeze|r1|r2|r2_grid`; δ grid inputs `python -m pbu.delta_grid --split test` | `results/stage1`, `results/stage2` |
| Revision analyses (calibration v2, imbalance, decomposition, R1 simulation) | `python -m pbu.revision2 calib2|detect|r1sim|decompose` | `results/stage2/*.json` |
| E001 chemistry baseline | `python -m pbu.research_v7 chemprior` | `research/results/E001_chemprior.json` |
| E002 pressure-only permutation | `python -m pbu.research_v7 nc1b` | `E002_nc1b.json` |
| E003 cross-model deviation | `python -m pbu.research_v7 hetero` | `E003_hetero_ensemble.json` |
| E004 calibration transfer | `python -m pbu.e004_extrap dev` then `final` | `E004_extrap_{dev,final}.json` |
| E005 second reference | `python -m pbu.wbm_external run`; `python -m pbu.wbm_analysis research/results/wbm/wbm_test_mace.parquet` | `E005_wbm_matpes.json` |
| E006 shift strata | `python -m pbu.research_v7 shift_strata` | `E006_shift_strata.json` |
| E007 selection audit | `python -m pbu.research_v7 selection_audit` | `E007_selection_audit.json` |
| Figures | `python paper/make_figures.py`, `make_revision_figures.py`, `make_v7_figures.py` | `paper/figures/` |
| Manuscript v9 | `cd paper && PAPER_SRC=manuscript_v9.md PAPER_OUT=paper_v9 python build_paper.py` (and `supplementary_v9`) | `paper/paper_v9.pdf` |
| Tests | `python -m pytest tests` | — |

Every run appends a line to `registry/runs.jsonl` (code version, checkpoint, split hash, hardware). The experiment registry is `research/EXPERIMENT_REGISTRY.csv`.

## Version 11
Quick check without model runs: `PYTHONPATH=. python research/ext/verify_v11.py`. Full order of commands: `research/ext/docs/REPRODUCIBILITY_GUIDE.md` (E013–E018), then `run_e019.sh`, `run_v11.sh`, `run_v11b.sh` and `run_e028.sh`, each followed by its analysis script.
