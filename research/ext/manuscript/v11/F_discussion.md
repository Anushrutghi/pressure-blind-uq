# 11. Discussion

**Reliability is conditional.** The central hypothesis survived, in a specific form. Strain ranked errors well on Alexandria and had no value on OpenCSP or OMat24 as a whole, although it kept some on the chemical systems shared with Alexandria. Latent distance worked where elements were missing and was weak elsewhere, for models trained on MPtrj and on OMat24. Intervals calibrated on one dataset lost coverage on another. The first version of our decision rule improved ranking within a generator and not across generators, and the corrected version is validated within a generator only.

**One signal was less conditional than the others.** Disagreement between two architectures found more severe errors than the usual ensemble on both external datasets, in predictions fixed before the second model was run. The three MACE models differ in size and share an architecture, training data and, as Section 8.1 shows, a large part of their signed errors. Agreement among them is therefore weak evidence of accuracy. CHGNet shares the training data as well, so the gain does not need different data. What it does share with the MACE models remains a blind spot, and an error common to both architectures stays invisible to the signal.

The idea of comparing architectures is not ours. Liu *et al.* [18] proposed a heterogeneous ensemble as a universal metric, and Chtchelkatchev *et al.* [33] used the disagreement of two architectures to select high-pressure structures for DFT in one ternary system. Our contribution is the test. The advantage over a same-architecture ensemble holds under compression, on two datasets with other generators and references, and under predictions that could have failed. One of them, H3, was not established.

**Why simple may transfer better than learned.** On OpenCSP the fitted guard gained from combining signals. On OMat24 it did worse than the single best input. A plausible reason, which we did not test, is that the combination learned how much weight a missing element deserves in a source where one structure in five has one, and that this weight is of little use where one in fifty does.

**What a user can do now.**

- Run a second potential with a different architecture, remove per-element offsets between the two models, and recompute the structures with the largest disagreement first.
- Check the elements. If one is nearly absent from the training data, treat the prediction as unreliable whatever the uncertainty says.
- Before accepting predictions without DFT, label about 1,000 structures from the target source, set the calibration limit stricter than the error rate that is tolerable, and check the accepted error rate separately at the highest pressures.
- Do not carry a threshold, an interval or a ranking of methods from one source to another without such a check.

**Detecting and certifying are different tasks.** Disagreement alone was among the best signals for finding severe errors and could not define a group safe enough to accept. The combined score could. Studies that report only a correlation or an AUROC do not show which of the two tasks a signal can do.

**For evaluation practice.** Four of seven statements drawn from our first benchmark were contradicted on the second dataset, and our own framework failed its first validation criterion. Each would have been reported as a finding had we stopped one step earlier. We suggest that studies of uncertainty under physical shift use at least two datasets that differ in how structures were generated, report results with and without elements absent from the training data, report the worst subgroup next to the average, and fix statements on one dataset before testing them on another.
