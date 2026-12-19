# 10. Same architecture, different training data

Every model judged on external data so far was trained on MPtrj. We therefore applied MACE-OMAT-0 medium, the same architecture trained on OMat24, to 2,500 structures of OpenCSP sample 1, with its own offsets and its own latent reference (E026). Three statements were fixed in advance.

**Table 15.** Pre-registered decisions on the change of training data. Intervals adjusted for three decisions.

| ID | Statement | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| T1 | Latent distance stays weak (< 0.30) where the model's reference covers every element (1,682 structures) | correlation 0.15 [0.09, 0.21] | supported |
| T2 | Model strain stays below 0.10 | correlation −0.05 [−0.10, −0.003] | supported |
| T3 | Disagreement between the two models ranks the errors of the MPtrj-trained model better than the three-member ensemble | +0.57 [0.52, 0.61] | supported |

- **Two negative findings are not specific to MPtrj.** Latent distance within covered chemistry, and strain, are as weak for the OMat24-trained model as for the MPtrj-trained one.
- **More training data reduced the errors and did not remove the blind spot.** The mean error fell from 0.60 to 0.22 eV/atom. Structures with an element missing from the MPtrj reference still have a median error about four times that of the others (0.26 against 0.06 eV/atom).
- **Coverage remains the informative part of latent distance.** Over all 2,500 structures, including the 33% with an element that the OMat24 reference barely contains, latent distance reaches 0.48. Where every element is covered it reaches 0.15.
- **T3 needs a careful reading.** The disagreement ranks the errors of the MPtrj-trained model at 0.78. The second model is much more accurate, so its difference from the first is close to the first model's error. T3 shows that a better model exposes the errors of a worse one. It does not show that disagreement measures uncertainty in general. Judged on the errors of the *better* model, the same disagreement reaches 0.45, and 0.27 without the elements missing from the MPtrj reference.

A user who has access to the better model should use it for the prediction itself. The disagreement then serves as a warning of moderate strength.
