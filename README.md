# When do uncertainty warnings for universal interatomic potentials hold under compression?

Code, frozen protocols and results of the experiments, by Anushrut Ghimire.

## Main results

- **Disagreement between two architectures** (MACE-MP-0 and CHGNet) finds 52% of severe errors when 10% of structures go to DFT, on OpenCSP and on OMat24. A three-member MACE ensemble finds 24% and 41%. The predictions were fixed before CHGNet was run on these samples.
- **An acceptance rule** accepted 61% of 3,000 new OpenCSP structures, with 4.8% errors above 0.5 eV/atom against 25% in the whole sample. Its first version had failed its own criterion. It needs about 1,000 local labels and was not validated for other generators.
- **Rankings of warning signals do not transfer.** Four of seven statements from the first benchmark (Alexandria) were contradicted on external data. Where the earlier experiments (E001–E011) and the external tests (E013–E028) differ, the external tests hold.

![Share of severe errors found against share of structures sent to DFT](figures/severe_errors_found.png)

Share of severe errors found against the share of structures sent to DFT, on the two external datasets.

![Share of large errors by pressure](figures/accepted_errors_by_pressure.png)

Share of large errors by pressure among all structures (E028) and among those accepted by the cross-model guard, with the original procedure (E025 sample) and the corrected one (E028 sample).

More graphs are in [`figures/`](figures/).

## Check the main numbers in one minute

```bash
pip install numpy pandas scipy pyarrow
PYTHONPATH=. python research/ext/verify_v11.py
```

This recomputes 11 main estimates from the per-structure result files. It does not run a model.

## Contents

| Path | Contents |
|---|---|
| `pbu/`, `tests/`, `configs/` | analysis package, unit tests, frozen configuration and splits |
| `notebooks/` | Kaggle GPU scripts for ORB-v3, MatterSim and MACE |
| `results/`, `research/results/`, `research/archive/` | results of the first experiments (E001–E011) |
| `research/ext/` | code for the external tests (E013–E028) |
| `research/ext/results/` | their results, sample manifests and per-structure errors |
| `research/ext/protocols/`, `research/protocols/`, `research/protocol/` | protocols frozen before the runs they describe |
| `research/audit/`, `research/ext/audit/` | separate checks |
| `definitions.md`, `registry/` | definitions of metrics and failures, run log |

## Rerunning

See [`REPRODUCE.md`](REPRODUCE.md) and the [guide to the external tests](research/ext/docs/REPRODUCIBILITY_GUIDE.md). [`PROVENANCE.md`](PROVENANCE.md) lists when each protocol was frozen.

The datasets (Alexandria, WBM-MatPES, OpenCSP, MPtrj and OMat24) are public and not copied here. The raw model outputs (about 610 MB) are too large for GitHub.

## License

Code: MIT (see `LICENSE`). Figures: © the author.
