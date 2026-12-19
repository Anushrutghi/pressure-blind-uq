# Amendment 3 to protocol V11: corrected acceptance step on new data (E028)

Written on 2026-12-19, after E021, E024, E025 and E026 were read and before any E027 analysis. At this moment CHGNet has scored part of the E025 structures; none of those outputs has been compared with a label or with a MACE output. The decisions G1–G8, T1–T3, M1–M2 and H1–H9 and their verdicts stay unchanged and will be reported as they are.

**Reason.** In E025 the acceptance tier of PRESSURE-GUARD was empty. A post hoc analysis showed why: the procedure starts with the strictest 5% of 500 calibration structures, 25 in all, where one large error is enough to fail. A corrected procedure must be tested on data that did not suggest the correction.

**Data.** 4,000 chemical systems of OpenCSP not used in E014, E019, E021 or E025 and absent from Alexandria-HP; one structure each, natural mix over 0–100 GPa, seed 20261280. The first 1,000 are for calibration, the other 3,000 for testing. Offsets from E014. The generator and the DFT reference are the same as in development, so E028 tests new chemical systems and not a new generator.

**Frozen procedure.** Score: the cross-model guard of Amendment 2, unchanged (file hashes in `results/guard_cross_frozen.json`). Acceptance:
1. start with the 10% of calibration structures that have the lowest scores (100 structures), then widen in steps of 5%;
2. stop at the first step where the one-sided 90% Clopper–Pearson bound of the large-error rate (> 0.5 eV/atom) exceeds **8%**; keep the last step that passed.

The calibration limit is 8% and the claim tested is 10%. The margin is deliberate: a limit equal to the claim would leave the test with little power.

**Decisions** (four; own family at 5%, intervals at 1 − 0.05/4; 4,000 bootstrap resamples)

| ID | Statement | Supported if |
|---|---|---|
| K1 | Accepted structures contain at most 10% large errors | upper adjusted Clopper–Pearson bound ≤ 0.10; estimate ≤ 0.10 only: "met, not established" |
| K2 | At least 20% of the structures are accepted | lower adjusted bound > 0.20 |
| K3 | The cross-model guard finds more severe errors (> 1 eV/atom) at a 10% budget than ensemble spread | lower adjusted bound of the recall difference > 0 |
| K4 | Cross-model disagreement ranks energy errors better than ensemble spread (within-bin Spearman) | lower adjusted bound > 0 |

**The corrected framework is called validated for new chemical systems from the same generator only if K1, K2 and K3 are all supported.** E028 cannot show transfer to another generator or reference; G2 and H3, H5, H7, H9 speak to that.

**Secondary, no verdict:** the same procedure with the learned guard, the simple guard, ensemble spread, disagreement alone and latent distance; severe errors inside the accepted tier; accepted error rate by pressure bin, by number of elements, and by missing element; recall at 1–50% budgets.

If severe errors number fewer than 30 in the test set, the threshold for K3 is the 95th percentile of the error. Structures on which a model fails are counted and kept with the median disagreement, as in E027. The analysis is run once, after E027. No further experiment will be added to version 11 in reaction to its result.
