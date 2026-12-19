# 9. PRESSURE-GUARD: a frozen decision rule tested on new data

## 9.1 Design

The framework sorts structures into three tiers: recompute with DFT, review, and accept. Two scores were fitted on OpenCSP samples 1 and 2 and then frozen. The *simple guard* is a logistic model on the missing-element flag, ensemble spread and their product. The *learned guard*, primary, uses boosted trees on the flag, ensemble spread, the largest atomic force disagreement, pressure spread, model pressure, atom count and latent distance. The accept tier is the largest set of low-scored structures for which a calibration sample from the target dataset shows at most 10% large errors with 90% confidence.

## 9.2 Prospective results

**Table 11.** Eight pre-registered decisions (E024, E025). Intervals adjusted for eight decisions. Severe means above 1 eV/atom on OpenCSP. On OMat24 only 12 of 3,924 test structures exceed that value, so the fallback fixed in the protocol applies: the 95th percentile of the error, 0.38 eV/atom.

| ID | Statement | Data | Estimate [adjusted interval] | Verdict |
|---|---|---|---|---|
| G1 | Learned guard finds more severe errors than ensemble spread, 10% budget | OpenCSP | +0.21 [0.14, 0.28] | supported |
| G2 | same | OMat24 | −0.02 [−0.10, 0.06] | **inconclusive** |
| G3 | Simple guard finds more than ensemble spread, 20% budget | OpenCSP | +0.11 [0.01, 0.22] | supported |
| G4 | Learned guard has higher AUROC than latent distance | OMat24 | +0.06 [0.01, 0.11] | supported |
| G5 | Accepted structures contain at most 10% large errors | OpenCSP | nothing accepted | **not met** |
| G6 | same | OMat24 | 2.4% (upper bound 3.1%) | supported, uninformative |
| G7 | Ensemble spread ranks errors better than latent distance, no missing element | OMat24 | +0.20 [0.15, 0.26] | supported |
| G8 | Model strain ranks errors better than latent distance | OMat24 | −0.30 [−0.35, −0.24] | **contradicted** |

**Under the criterion fixed in advance, the framework is not validated on either dataset.** On OpenCSP it ranks better and its acceptance tier is empty. On OMat24 the acceptance criterion is met and the ranking is no better than ensemble spread.

**Table 12.** Share of severe errors found.

| Signal | OpenCSP, 10% budget | OpenCSP, 20% | OMat24, 10% | OMat24, 20% |
|---|---|---|---|---|
| Learned guard | **0.45** | **0.68** | 0.39 | 0.59 |
| Simple guard | 0.29 | 0.53 | 0.40 | 0.59 |
| Ensemble spread | 0.24 | 0.42 | **0.41** | 0.59 |
| Latent distance, maximum | 0.26 | 0.52 | 0.24 | 0.41 |
| Model strain | – | – | 0.16 | 0.25 |

- **Ranking gains hold within a generator.** On unseen chemical systems from the same source, the learned guard finds nearly twice as many severe errors as ensemble spread at a 10% budget.
- **They do not transfer to another generator.** OMat24 has few missing elements (2% of structures against 20%), and the extra inputs then add nothing to ensemble spread.
- **G6 says little.** Only 2.4% of all OMat24 test structures have a large error, so accepting nearly all of them (99.97%) meets the criterion without any help from the score.
- **Strain fails again.** Its correlation on OMat24 is −0.16. Its value on Alexandria, where structures are relaxed at each pressure, has now failed to appear on two datasets with other structure types.

## 9.3 Why the acceptance tier was empty (post hoc)

The test starts with the 5% of calibration structures that have the lowest scores, here 25. With so few, a single large error is enough to fail the bound, and one was present. The procedure then stops, although the next step would have passed (1 large error among 50 structures, upper bound 7.6%). On the test data, the structures below the corresponding 20% threshold contained 5.3% large errors. The failure therefore reflects a first step that is too small for the calibration sample, and does not show that the score is uninformative. We do not change the verdict: a corrected procedure needs its own test on new data.

The simple guard, reported as secondary, passed the same test. It accepted 38% of the OpenCSP structures with 6.8% large errors, against 25.7% in the whole sample. Those accepted structures still included 20 of the 353 severe errors.

## 9.4 Adding a second architecture (E027)

The exploratory benchmark of Section 8.1 had singled out the disagreement between MACE medium and CHGNet. Before CHGNet was run on any of the three new samples, we fixed nine predictions about this signal and about a *cross-model guard*, which is the learned guard with the disagreement as an additional input, refitted on sample 1 only.

**Table 13.** Pre-registered decisions on cross-model disagreement (E027). Intervals adjusted for nine decisions. Severe errors as in Table 11.

| ID | Statement | Data | Estimate [adjusted interval] | Verdict |
|---|---|---|---|---|
| H1 | Disagreement ranks errors better than ensemble spread | OpenCSP, sample 2 | +0.32 [0.28, 0.37] | supported |
| H2 | same | OpenCSP, sample 3 | +0.32 [0.27, 0.38] | supported |
| H3 | same | OMat24 | +0.04 [−0.01, 0.09] | **inconclusive** |
| H4 | Disagreement finds more severe errors, 10% budget | OpenCSP, sample 3 | +0.28 [0.20, 0.36] | supported |
| H5 | same | OMat24 | +0.12 [0.02, 0.22] | supported |
| H6 | Cross-model guard finds more severe errors than the learned guard, 10% budget | OpenCSP, sample 3 | +0.14 [0.08, 0.21] | supported |
| H7 | same | OMat24 | +0.10 [0.01, 0.20] | supported |
| H8 | Structures accepted by the cross-model guard contain at most 10% large errors | OpenCSP, sample 3 | 8.3% (upper bound 9.9%) | supported |
| H9 | same | OMat24 | 2.3% (upper bound 3.0%) | supported, uninformative |

- **Architecture carries information that model size does not.** On sample 3, disagreement ranks errors at 0.58 and the three-member ensemble at 0.25. Its AUROC for severe errors is 0.91 against 0.66. It needs one extra model where the ensemble needs two.
- **It is the first signal here that finds more severe errors than ensemble spread on both external datasets.** At a 10% budget it finds 52% of them on each, against 24% (OpenCSP) and 41% (OMat24). For ranking all errors on OMat24 its advantage is small and not established.
- **The learned combination is not better everywhere.** On OpenCSP the cross-model guard finds 59% of severe errors at a 10% budget, more than disagreement alone (52%). On OMat24 it finds 49%, less than disagreement alone (52%). A single transparent signal transferred at least as well as a fitted model.
- **Acceptance was useful on OpenCSP.** The cross-model guard accepted 72% of the structures, with 8.3% large errors against 25.7% in the whole sample. The accepted structures still contain 24 of the 353 severe errors.
- **On OMat24 acceptance was again trivial.** It accepted 99.9% of the structures, and 193 of 197 errors above the fallback threshold were among them.

![](../../figures/v11_cross.png)
**Figure 2.** Share of severe errors found against the share of structures sent to DFT, on the two prospective datasets (E024, E025, E027).

**The 10% limit holds on average and not in every group (post hoc).** Among accepted OpenCSP structures the large-error rate rises from 2% at 0–20 GPa to 14% at 80–100 GPa. It is 21% for structures with a missing element and 7% for the others. This repeats the lesson of Section 7: a correct average can hide a failing subgroup, and here it is the high-pressure one that matters most to the user.

## 9.5 A corrected acceptance rule on new data (E028)

Section 9.3 traced the empty acceptance tier to a first step that was too small. We changed the procedure in two ways: it starts with 10% of 1,000 calibration structures, and it stops when the 90% confidence bound exceeds 8%, stricter than the 10% that is claimed. The score is the cross-model guard, unchanged. This version was frozen before any result of Section 9.4 was known. It was then applied to 4,000 OpenCSP systems not used before.

**Table 14.** Pre-registered decisions on the corrected rule (E028); 3,000 test structures. Bounds and intervals adjusted for four decisions.

| ID | Statement | Estimate [adjusted bound or interval] | Verdict |
|---|---|---|---|
| K1 | Accepted structures contain at most 10% large errors | 4.8% (upper bound 6.1%) | supported |
| K2 | At least 20% of the structures are accepted | 61% (lower bound 59%) | supported |
| K3 | The cross-model guard finds more severe errors than ensemble spread, 10% budget | +0.36 [0.30, 0.44] | supported |
| K4 | Disagreement ranks errors better than ensemble spread | +0.35 [0.30, 0.41] | supported |

**By the criterion fixed in advance, the corrected rule is validated for new chemical systems from this generator.**

- **Few severe errors pass.** Of 349 errors above 1 eV/atom, 3 are among the 1,817 accepted structures.
- **The weaker groups improved and remain weaker (secondary).** The large-error rate among accepted structures is 2% at 0–20 GPa and 8.9% at 80–100 GPa (30 of 336; Fig. 3). It is 12.5% for accepted structures with a missing element (7 of 56), too few for a firm statement.
- **The second architecture pays off in coverage (secondary).** With the same procedure the learned guard, which lacks the disagreement, accepts 32% and the simple guard 23%, at similar error rates.
- **Single signals cannot accept (secondary).** Disagreement, ensemble spread and latent distance each failed the first step and accepted nothing. A signal that finds the worst structures is not automatically able to certify the best ones.
- **The rule has a fixed cost.** It needs 1,000 DFT labels from the target source and four models. If all structures that are not accepted are recomputed, it starts to save calculations after about 1,650 further structures.

![](../../figures/v11_accept.png)
**Figure 3.** Share of large errors by pressure among all structures (E028) and among those accepted by the cross-model guard, with the original procedure (E025 sample) and the corrected one (E028 sample).

**The results do not depend on the alignment method (post hoc).** With least-squares instead of Huber offsets, disagreement still finds 52% of severe errors at a 10% budget on both datasets of Table 13, against 24% and 39% for the ensemble. The large-error rate among structures accepted in E028 is 5.3% with least-squares offsets and 4.7% with least-absolute-deviation offsets.

This result does not extend to other generators. On OMat24, where few errors are large, the acceptance test could not show a benefit (Table 13).
