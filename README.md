# When do uncertainty warnings for universal interatomic potentials hold under compression?

Code, frozen protocols and results for the preprint:

> Anushrut Ghimire. *Disagreement Between Architectures Warns of Failure in Universal Interatomic Potentials Under Compression: Prospective Tests on Two External Datasets.* Preprint, version 11 (December 2026).

- Paper: [`paper/v11/MANUSCRIPT_V11.pdf`](paper/v11/MANUSCRIPT_V11.pdf)
- Supplement: [`paper/v11/SUPPLEMENTARY_V11.pdf`](paper/v11/SUPPLEMENTARY_V11.pdf)

## Main findings

Intervals and caveats are in the paper.

- **Disagreement between two architectures** (MACE-MP-0 and CHGNet) finds 52% of severe errors when 10% of structures go to DFT, on OpenCSP and on OMat24. A three-member MACE ensemble finds 24% and 41%. The predictions were fixed before CHGNet was run on these samples.
- **An acceptance rule** accepted 61% of 3,000 new OpenCSP structures, with 4.8% errors above 0.5 eV/atom against 25% in the whole sample. Its first version had failed its own criterion. It needs about 1,000 local labels and was not validated for other generators.
- **Rankings of warning signals do not transfer.** Four of seven statements from the first benchmark were contradicted on external data.

Version 11 replaces version 9. Where they differ, version 11 holds: version 9's claims about strain as the better warning, about lanthanide compounds and about catastrophic failures were restricted or withdrawn (`research/ext/docs/RESEARCH_CHANGELOG.md`).

## Check the main numbers in one minute

```bash
pip install numpy pandas scipy pyarrow
PYTHONPATH=. python research/ext/verify_v11.py
python research/ext/audit/check_manuscript.py
```

The first script recomputes 11 main estimates from the per-structure result files. The second compares 270 numbers printed in the paper with the result files. Neither runs a model. [`VERIFICATION_KIT.md`](VERIFICATION_KIT.md) guides a person who wants to check the study independently.

## Version 11 files (`research/ext/`)

| Path | Contents |
|---|---|
| `protocols/` | protocols and amendments, frozen before the runs they describe |
| `*_sets.py`, `score.py`, `iso.py` | sampling and label-blind model runs |
| `v11_analyse.py`, `v11_cross.py`, `e028_analyse.py` | frozen analyses (E021 and E024–E026; E027; E028) |
| `results/` | result files, sample manifests, per-structure rows, frozen guard models |
| `audit/` | checks that import no project code |
| `docs/` | data and model provenance, changelog, experiment registry |
| `manuscript/`, `figures/` | sources of the paper, supplement and figures |

Rerunning from raw data also needs the public datasets, the model checkpoints and the raw model outputs (about 610 MB compressed). The raw outputs are too large for GitHub and will be archived separately. OpenCSP and OMat24 are distributed by their authors under CC BY 4.0; the manifests here list the sampled structures with their reference energies.

# Earlier work: version 9

- Paper: [`paper/paper_v9.pdf`](paper/paper_v9.pdf), supplement: [`paper/supplementary_v9.pdf`](paper/supplementary_v9.pdf)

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