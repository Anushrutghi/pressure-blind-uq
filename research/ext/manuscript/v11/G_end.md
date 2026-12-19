# 12. Limitations

- **Model families.** The main tests judge MACE-MP-0 medium. CHGNet shares its training data, and MACE-OMAT-0 shares its architecture. ORB-v3 and MatterSim were not run on the external datasets. We make no claim about uMLIPs in general.
- **The validated rule was tested on one generator.** All four OpenCSP samples come from the same random-search workflow and the same DFT settings. Success on new chemical systems from OpenCSP is not transfer to a new source.
- **OMat24 is not an independent source of crystals.** Its parent structures come from the Alexandria PBE database, and 8% of its sampled systems also occur in the OpenCSP data on which the framework was developed. Leaving those out changed no sign and no acceptance result.
- **Few severe errors on OMat24.** Only 12 test structures exceed 1 eV/atom, so the fallback threshold of 0.38 eV/atom applies there. Detection results on the two datasets therefore refer to different error sizes.
- **Cause is not isolated.** The controlled comparisons change fewer factors at a time and do not separate structure type from DFT reference. The support for M1 disappears when offsets are removed on both sides.
- **Reference alignment.** Offsets come from low-pressure structures whose residual includes model error. Their uncertainty is not propagated into the intervals.
- **The ensemble is not a matched deep ensemble.** Its members differ in size, and three is a small number. Trained reliability classifiers [29] and last-layer methods were not compared.
- **Thresholds are coarse.** Errors of 0.5 and 1 eV/atom are far above the few to tens of meV/atom that decide phase stability. An accepted structure is not certified as accurate enough for a phase diagram.
- **Acceptance needs labels.** The validated procedure used 1,000 DFT labels from the target source, and smaller calibration samples were not tested with it. The stated error rate is an average and is higher at 80–100 GPa and for missing elements.
- **One pair of architectures.** The disagreement was tested for MACE-MP-0 medium with CHGNet only. Both were trained on MPtrj, and errors that they share stay undetected.
- **The correction followed a failure.** The acceptance rule was redesigned after its first test failed. E028 used new data and a frozen procedure, and it is a single confirmation by the same author.
- **Rounding in one frozen analysis.** In E027 (H8) a floating-point rounding step admitted one more calibration structure than intended, 351 of 500. The exact rule gives 8.0% instead of 8.3% and the same verdict. E028 does not have this issue.
- **Geometry.** Errors are evaluated at given geometries. Relaxation by the model, phase transitions, phonons and dynamics are not covered.
- **Noble gases are over-represented** in the OpenCSP samples compared with most applications. Results are therefore also given without missing elements.
- **Registration.** Protocols were frozen with version-control tags in the project repository and not in an external registry. Multiplicity is controlled within each protocol and not across them. The Alexandria test split was used repeatedly.
- **No DFT timings.** Savings are given as shares of structures and not as computing time.
- **Literature search.** It was targeted and not systematic.
- **Review.** No human domain expert has reviewed this work.

# 13. Reproducibility and data availability

The Alexandria benchmark, WBM-MatPES, OpenCSP, MPtrj and OMat24 are public. Code, protocols, sample manifests, frozen guard files with their hashes, result files and per-structure errors and signals are at https://github.com/Anushrutghi/pressure-blind-uq, for the experiments reported here and for the earlier stages of the project. The script `research/ext/verify_v11.py` recomputes the main estimates from these files without running a model. The raw model outputs (about 610 MB) and the original repository history, which holds the protocol tags, **have not yet been deposited**. Every frozen analysis was run once. Its main estimates were recomputed by scripts that import no project code (Supplementary Information). E026, E027 and E028 were rerun from a fresh copy of the repository with the stored model outputs and gave identical result files. This was done on the same computer and with the same software environment. A complete rerun on another machine, including the model calculations, has not been done.
