# When do uncertainty warnings for universal interatomic potentials hold under compression?

> Anushrut Ghimire. *Disagreement Between Architectures Warns of Failure in Universal Interatomic Potentials Under Compression: Prospective Tests on Two External Datasets.* Preprint, December 2026.

**[Read the paper (PDF)](paper/v11/MANUSCRIPT_V11.pdf)** · [Supplement (PDF)](paper/v11/SUPPLEMENTARY_V11.pdf) · [All figures](figures/)

## Main findings

Intervals and caveats are in the paper.

- **Disagreement between two architectures** (MACE-MP-0 and CHGNet) finds 52% of severe errors when 10% of structures go to DFT, on OpenCSP and on OMat24. A three-member MACE ensemble finds 24% and 41%. The predictions were fixed before CHGNet was run on these samples.
- **An acceptance rule** accepted 61% of 3,000 new OpenCSP structures, with 4.8% errors above 0.5 eV/atom against 25% in the whole sample. Its first version had failed its own criterion. It needs about 1,000 local labels and was not validated for other generators.
- **Rankings of warning signals do not transfer.** Four of seven statements from the first benchmark were contradicted on external data.

## Figures

![Share of severe errors found against share of structures sent to DFT](figures/figure_2_severe_errors_found.png)

**Figure 2.** Share of severe errors found against the share of structures sent to DFT, on the two prospective datasets.

![Share of large errors by pressure](figures/figure_3_accepted_errors_by_pressure.png)

**Figure 3.** Share of large errors by pressure among all structures (E028) and among those accepted by the cross-model guard, with the original procedure (E025 sample) and the corrected one (E028 sample).

![Coverage of nominal 90% intervals](figures/figure_1_calibration.png)

**Figure 1.** Coverage of nominal 90% intervals over all structures and in the worst subgroup, within a dataset and after transfer (exploratory).

## Code and data

This page holds only the papers and figures. The code, frozen protocols and result files named in the paper, including `research/ext/verify_v11.py`, are in the [full research record](https://github.com/Anushrutghi/pressure-blind-uq/tree/78309fac5ec6924c7ebe84351e06a389f27c4000).

## Earlier version

[Version 9](paper/paper_v9.pdf) and its [supplement](paper/supplementary_v9.pdf) are kept for the record. Where the two differ, the current paper holds: version 9's claims about strain as the better warning, about lanthanide compounds and about catastrophic failures were restricted or withdrawn.

## License

Code: MIT (see `LICENSE`). Paper text and figures: © the author; please cite the preprint.
