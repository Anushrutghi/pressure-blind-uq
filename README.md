# What do uMLIP uncertainty estimates capture under compression?

Code, frozen protocols and results for the preprint:

> Anushrut Ghimire. *What Do the Uncertainty Estimates of Two Universal Interatomic Potentials Capture Under Compression? Composition, Strain and Catastrophic Failures.* Preprint, version 9 (December 2026).

- Paper: [`paper/paper_v9.pdf`](paper/paper_v9.pdf)
- Supplement: [`paper/supplementary_v9.pdf`](paper/supplementary_v9.pdf)

## What the study does

We evaluate the native uncertainty of **MACE-MP-0** (latent-distance score) and **ORB-v3** (confidence head) on 64,085 Alexandria PBE structures from 0 to 150 GPa. We compare these scores with two baselines that need no uncertainty method: compression strain, and a lookup by chemistry and pressure. Conclusions are re-tested against a second DFT reference (WBM-MatPES, 38,219 structures) and with strain taken from the model's own relaxations.

Main findings (see the paper for intervals and caveats):
- MACE-MP-0's uncertainty does not lose ranking ability from 25 to 150 GPa, but for non-lanthanide compounds it is weak throughout.
- It largely encodes composition. Given strain, it adds only +0.02 to +0.07 Spearman.
- It flags the catastrophic (>10 eV/atom) failures well.
- ORB-v3's confidence head does not rank energy errors on its own.
- Calibration must be fitted per pressure, and it does not transfer across DFT references.

## Repository layout

| Path | Contents |
|---|---|
| `pbu/` | analysis package (data loading, splits, scores, all experiments) |
| `tests/` | unit tests (`python -m pytest tests`) |
| `configs/` | frozen protocol configuration and chemical-system splits |
| `definitions.md` | frozen definitions of metrics and failures (protocol v6) |
| `research/protocols/`, `research/protocol/` | pre-registration documents (E004, E007, E011, step 4 plan) |
| `research/EXPERIMENT_REGISTRY.csv`, `registry/runs.jsonl` | experiment registry and run log (code version, checkpoint, split hash) |
| `research/results/`, `results/` | result files behind every number in the paper |
| `research/archive/E010_raw/` | raw outputs of the pre-registered replication, with checksums |
| `research/audit/` | post hoc and audit analysis scripts |
| `research/*.md` | experiment reports, independent reviews, audits and responses |
| `notebooks/` | Kaggle (T4 GPU) scripts used for ORB-v3 and MatterSim single points |
| `paper/` | manuscript sources, PDFs, figures, figure and PDF build scripts |

## Reproducing

See [`REPRODUCE.md`](REPRODUCE.md) for the commands behind each result. In short:

```bash
uv venv .venv --python 3.11
uv pip install --python .venv/bin/python -r requirements.txt
export PYTHONPATH=. PBU_LATENT_DIR=latent_kaggle
python -m pytest tests
```

Everything runs on CPU, except the ORB-v3 and MatterSim single points, which used free Kaggle T4 GPUs.

**Data not included** (public; place it as shown before rerunning from raw data):
- **Alexandria high-pressure benchmark** (Loew et al., CC-BY-4.0), from https://alexandria.icams.rub.de/datasets.html. The files `pbe/benchmarks/pressure/P000…P150.json.bz2` go to `data/raw/alex_pressure/`; `pbu/data.py` reads them.
- **WBM-MatPES high-pressure test sets** (same site). The files `matpes_P*_test_00000.json.bz2` go to `data/raw/wbm_matpes/`; `pbu/wbm_external.py` reads them.
- **MPtrj and OMat24 reference frames, and the latent reference embeddings** (`results/latent*/`, about 290 MB per model). These are needed only to recompute uncertainty scores and are too large for GitHub; they will be archived separately.

The per-structure model predictions and scores the paper's analyses use are in `results/stage2/`, `research/results/` and `research/archive/`.

## Pre-registration and provenance

The frozen protocols were fixed as git tags in the original working repository. This public repository has a fresh history. See [`PROVENANCE.md`](PROVENANCE.md) for the original tag commits and times, and for how to verify them.

## License

Code: MIT (see `LICENSE`). Paper text and figures: © the author; please cite the preprint.
