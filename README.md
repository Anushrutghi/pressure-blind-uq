# When can we trust AI predictions for materials under high pressure?

This repository holds the code and results of a study by Anushrut Ghimire.

## The problem

AI models called *universal interatomic potentials* predict the energy of a material much faster than density-functional theory (DFT), the standard quantum-mechanical calculation. They learn mostly from materials near normal pressure. Under strong compression their errors grow, and nothing in the prediction itself shows that it is wrong.

A warning signal could help: trust the predictions that look safe, and recompute the risky ones with DFT. **This study tests which warning signals work under compression, and whether they still work on new data.**

## What was done

- **Model tested:** mainly MACE-MP-0 (medium size).
- **Warning signals compared:**
  - *Model disagreement:* how much MACE-MP-0 differs from CHGNet, a model with a different design.
  - *Ensemble spread:* how much three MACE models of different sizes differ from each other.
  - *Latent distance:* how unfamiliar the atoms look compared with the training data.
  - *Strain:* how strongly the material is compressed.
- **Data:** signals were first studied on the Alexandria benchmark (0–150 GPa), then tested on two other public datasets, OpenCSP (0–100 GPa) and OMat24 (0–150 GPa).
- **Fair testing:** for the main tests, the predictions and the analysis were fixed before the results were seen.

## What was found

**1. Disagreement between two different models is the better warning.** If the 10% of structures with the strongest warning are recomputed with DFT, this share of the severe errors is found:

| Warning signal | OpenCSP | OMat24 |
|---|---|---|
| Disagreement between MACE and CHGNet | **52%** | **52%** |
| Spread of three MACE models | 24% | 41% |
| Random choice | 10% | 10% |

*Severe* means an error above 1 eV/atom on OpenCSP. OMat24 has very few errors that large, so the limit there is 0.38 eV/atom.

![Share of severe errors found against share of structures sent to DFT](figures/severe_errors_found.png)

*Higher is better. The green line is the disagreement between MACE and CHGNet. The two "guard" lines are scores that combine several signals.*

**2. A rule can pick out safer predictions, within limits.** A rule that combines several signals accepted 61% of 3,000 new OpenCSP structures. Among those accepted, 4.8% had errors above 0.5 eV/atom, against 25% in the whole sample. The first version of the rule failed its test. This corrected version was then tested on new data.

![Share of large errors by pressure](figures/accepted_errors_by_pressure.png)

*Grey: all structures. Blue: accepted by the corrected rule. Green: accepted by the same score with the first procedure, on an earlier sample.*

**3. A signal that works on one dataset may fail on another.** Seven statements based on the Alexandria benchmark were tested on OpenCSP, and four were contradicted. Strain, for example, was useful on Alexandria but not on OpenCSP or OMat24.

More graphs are in [`figures/`](figures/).

## Limits

- The disagreement signal was tested for one pair of models only, MACE-MP-0 and CHGNet. An error that both models share stays hidden.
- The acceptance rule was confirmed on OpenCSP only, and it needs about 1,000 DFT results from the same kind of data.
- Errors of 0.5 to 1 eV/atom are very large. An accepted prediction is not necessarily accurate enough to decide which material phase is stable.
- Some early results (E001–E011) did not hold in the later external tests. Where they differ, rely on the later tests (E013–E028).

## Check the main numbers

This takes about a minute and does not run any AI model:

```bash
git clone https://github.com/Anushrutghi/pressure-blind-uq.git
cd pressure-blind-uq
pip install numpy pandas scipy pyarrow
PYTHONPATH=. python research/ext/verify_v11.py
```

It recalculates 11 main results from the saved errors of each structure. Each line should end with `OK`.

## What is in each folder

| Folder | Contents |
|---|---|
| `research/ext/` | code for the external tests (E013–E028) |
| `research/ext/results/` | results of those tests |
| `research/ext/protocols/` | test plans for E013–E028 |
| `pbu/`, `configs/`, `notebooks/` | code and settings for the first experiments (E001–E011) |
| `results/`, `research/results/` | results of the first experiments |
| `figures/` | graphs |
| `tests/` | software tests |

To rerun the experiments, see [`REPRODUCE.md`](REPRODUCE.md) and the [guide to the external tests](research/ext/docs/REPRODUCIBILITY_GUIDE.md). The public datasets and the raw model outputs (about 610 MB) are not included because of their size. [`PROVENANCE.md`](PROVENANCE.md) lists when each test plan was fixed.

## Citation and licence

To cite this work, use the "Cite this repository" button on GitHub. The code is under the MIT licence (see [`LICENSE`](LICENSE)). Figures: © Anushrut Ghimire.
