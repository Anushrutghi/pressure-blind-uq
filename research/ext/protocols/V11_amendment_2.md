# Amendment 2 to protocol V11: disagreement between architectures (E027)

Written while the V11 samples were being scored. At this moment no V11 analysis has been run, no label of E024 or E025 has been compared with any model output, and CHGNet has not been run on E019, E024 or E025. The original decisions G1–G8 stay unchanged and are reported as the original test.

**Reason.** The exploratory benchmark E023 found that the disagreement between MACE-MP-0 medium and CHGNet ranks MACE's errors much better than the spread of three MACE models: 0.53 against 0.31 on E014 without missing elements, and 0.67 against 0.52 on Alexandria. Both models were trained on MPtrj and differ in architecture. This is a finding on data already seen, so it is tested here on new data. Disagreement between different pretrained models is not a new idea (Liu *et al.*, arXiv:2507.21297); what is tested is whether it survives compression and a change of dataset.

**Signal.** *Cross-model disagreement*: absolute difference of the energies per atom of CHGNet and MACE medium, after removing per-element offsets fitted by Huber regression to the same difference on the low-pressure offset structures of that dataset. No DFT label enters.

**Cross-model guard.** The learned guard of the main protocol with log disagreement as an additional input, refitted on the E014 test structures only (`cross_freeze.py`; hashes in `results/guard_cross_frozen.json`). Accept tier: same rule, same calibration structures.

**Decisions** (nine; own family at 5%, intervals at 1 − 0.05/9; 4,000 bootstrap resamples; same failure thresholds as the main protocol)

| ID | Statement | Data |
|---|---|---|
| H1 | Disagreement ranks energy errors better than ensemble spread (within-bin Spearman) | E019 |
| H2 | same | E025, OpenCSP |
| H3 | same | E024, OMat24 |
| H4 | Disagreement finds more severe errors at a 10% budget than ensemble spread | E025 |
| H5 | same | E024 |
| H6 | Cross-model guard finds more severe errors at a 10% budget than the learned guard | E025 |
| H7 | same | E024 |
| H8 | Structures accepted by the cross-model guard contain at most 10% large errors | E025 |
| H9 | same | E024 |

H1–H7 are supported if the lower adjusted bound is above 0, contradicted if the upper bound is below 0. H8 and H9 follow the wording of G5 and G6. H1 uses structures whose MACE errors are already known, so it counts as weaker evidence than H2–H7.

**Cost.** One prediction by CHGNet in addition to MACE medium, against two additional MACE models for the ensemble. The cross-model guard needs four models.
