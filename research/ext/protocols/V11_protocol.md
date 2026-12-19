# Protocol for version 11: E021–E026

Status: frozen with tag `protocol-V11` before any model is run on the new samples. Development used only data already seen (E014, E019; `guard_dev.py`, `results/guard_dev.json`).

## E021 Controlled comparison of shifts
One factor changes at a time as far as the available data allow. This is **controlled diagnosis, not causal proof**.

| Factor changed | Held fixed | Data |
|---|---|---|
| Chemistry (system in MPtrj or not) | generator, reference | within Alexandria; within OpenCSP (E019, no under-covered element) |
| Pressure | materials, generator, reference | Alexandria |
| DFT reference | materials, nearly geometry | Alexandria and WBM-MatPES (E017) |
| Generator and reference together | chemical system, pressure | **new matched pairs** |
| Generator, with a training-like reference | – | OMat24 (E024) against OpenCSP |
| Cell size; residual force | generator, reference | strata of OpenCSP |

**Matched pairs:** every Alexandria test-split chemical system that also occurs in OpenCSP at 40–60 or 80–100 GPa, one OpenCSP structure per system and bin, paired with the E018 material at 50 or 100 GPa. Model strain S_iso on both sides. Errors: OpenCSP with the E014 offsets; Alexandria raw (primary) and with per-element offsets removed (sensitivity).
- **M1:** strain ranks errors better on Alexandria than on OpenCSP for the same systems and pressures (difference of mean within-bin Spearman, paired bootstrap over systems). **M2:** the same for latent distance.

## E022 Calibration (stored predictions; exploratory, except the prospective part in E024/E025)
Split-conformal 90% intervals on |energy error| of MACE medium: global; per pressure; per chemistry class; per pressure × class; transferred to another reference, to unseen chemical systems and to OpenCSP; local recalibration with 50–1,000 labels of the target; adaptive conformal inference on a stream that switches domain. Coverage, median width, interval score and worst-subgroup coverage are reported together. Coverage guarantees hold only under exchangeability, so none is claimed for transfers.

## E023 Uncertainty benchmark
Signals from three MACE-MP-0 members: energy spread; mean and **largest atomic** force disagreement (local atomic uncertainty); pressure spread; latent distance (max, mean); model force size; pressure. Compared with the framework below. Cost is reported. Not available: matched deep ensembles (needs training).

## E024 and E025 PRESSURE-GUARD, prospective
**Data.**
- **E024, OMat24** (second external dataset; VASP PBE, rattled structures; test and validation files only): one structure per chemical system, none in Alexandria-HP; at most 40 atoms. Pressure bins 0–10, 10–20, 20–40, 40–150 GPa with 1,000 test and 125 calibration structures each; 2,000 others with |P| ≤ 5 GPa fit the offsets (Huber).
- **E025, OpenCSP:** 3,500 chemical systems not used in E014, E019 or E021, natural mix over 0–100 GPa; 500 calibration, 3,000 test. Offsets from E014.

**Framework (frozen).** Failure: energy error > 1 eV/atom (severe) for ranking; > 0.5 eV/atom (large) for acceptance.
1. *Score.* **Simple guard:** logistic model on the under-covered-element flag, log ensemble spread and their product. **Learned guard (primary; best on development data):** boosted trees on flag, log ensemble spread, log largest atomic force disagreement, log pressure spread, model pressure, atom count and log latent distance. Both fitted on E014 test + E019. Files and hashes in `results/guard_frozen.json`.
2. *DFT tier:* highest scores up to the budget.
3. *Accept tier:* the largest set of lowest scores for which the calibration structures show a large-error rate ≤ 10% with 90% confidence (Clopper–Pearson bound, fixed-sequence testing from the strictest threshold on a grid of 5% steps).
4. *Review tier:* the rest.

**Primary decisions (8; family-wise 5%, intervals at 1 − 0.05/8; 4,000 bootstrap resamples)**

| ID | Statement | Data | Supported if |
|---|---|---|---|
| G1 | Learned guard finds more severe errors at a 10% budget than ensemble spread | OpenCSP | lower bound of the recall difference > 0 |
| G2 | same | OMat24 | same |
| G3 | Simple guard finds more severe errors at a 20% budget than ensemble spread | OpenCSP | same |
| G4 | Learned guard has a higher AUROC for severe errors than latent distance | OMat24 | lower bound of the difference > 0 |
| G5 | Accepted structures contain at most 10% large errors (learned guard) | OpenCSP | upper adjusted bound of the rate ≤ 0.10, or estimate ≤ 0.10 ("met, not established") |
| G6 | same | OMat24 | same |
| G7 | Ensemble spread ranks energy errors better than latent distance (no under-covered element) | OMat24 | lower bound > 0 |
| G8 | Model strain ranks energy errors better than latent distance | OMat24 | lower bound > 0; upper bound < 0 is "contradicted" |

If severe errors number fewer than 30 in a dataset, the severe threshold there is the 95th percentile of the error, and this is stated.
**The framework is called validated only on datasets where the learned or simple guard beats ensemble spread in its primary decision and the acceptance criterion is met.** Failure on OMat24 will be reported as failure to transfer.

**Secondary:** budgets of 1–50% for random, pressure, strain (OMat24), latent distance, ensemble spread and both guards; AUROC, AUPRC, precision, false-alarm rate; thresholds 0.1, 0.25, 0.5, 1 and 2 eV/atom; error rate left after the DFT tier; tiers by dataset; conformal transfer.
**Not attempted:** detection lead time (no prediction trajectories) and structural collapse (too few relaxations).

## E026 Swap of training data, same architecture
MACE-OMAT-0 medium (trained on OMat24) on 1,250 E014 offset and 2,500 E014 test structures (250 per bin and class; random, seed 20261264; reduced from all 7,500 because the model is slow), with its own offsets and its own latent reference (5,000 random OMat24 training frames from the local 1M subset, seed 20261263).
- **T1:** latent distance stays weak (< 0.30) where every element has at least 5 reference atoms. **T2:** model strain (from MACE medium) stays below 0.10. **T3:** the disagreement between the two models, after offset alignment, ranks the MP-trained model's errors better than the three-member ensemble spread. Intervals at 1 − 0.05/3. OMat24 overlaps the chemistry and possibly the compositions of OpenCSP; this is stated.

## Notes before freezing
- A speed test ran MACE medium and MACE-OMAT-0 on 15 E024 structures after the guards had been fitted and before this tag. Five energies per model were printed; no label was read.
- In the learned guard an infinite latent distance is replaced by the largest finite value in the same sample.
- E022 uses stored predictions and is exploratory. Its prospective part is the acceptance criterion (G5, G6) and the conformal transfer to E024 and E025.
