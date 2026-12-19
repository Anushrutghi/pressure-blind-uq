---
title: "Warning Signals for Universal Interatomic Potentials Under Compression Depend on the Dataset: A Pre-registered External Test"
authors: "Anushrut Ghimire"
affiliation: "Independent researcher"
date: "December 2026 · Preprint, version 10 (draft) · Code and data: <a href='https://github.com/Anushrutghi/pressure-blind-uq'>github.com/Anushrutghi/pressure-blind-uq</a>"
keywords: "universal machine-learned interatomic potentials · uncertainty quantification · high-pressure materials science · distribution shift · external validation · DFT reference dependence"
---

::: abstract
Universal machine-learned interatomic potentials lose accuracy under compression, and users rely on warning signals such as uncertainty estimates to find unreliable predictions. These signals are usually judged on one benchmark, and rarely against what a user already knows: how compressed a structure is and which elements it contains. We compared latent distance, ensemble spread, a confidence head and compression strain for models of the MACE-MP-0 family, CHGNet and ORB-v3 on 64,085 relaxed structures from 0 to 150 GPa. We then froze seven statements and tested them for MACE-MP-0 on 5,000 independent structures whose chemical systems occur in neither the training data nor the first benchmark. Four of the seven were contradicted. Strain, which ranked errors better than latent distance on the first dataset, had no value on the second. Latent distance appeared to succeed there, but post hoc analysis traced most of this to noble-gas elements missing from its reference set; without them it was weak on both datasets. Ensemble spread was then the best signal, although its members can share the same blind spots. An earlier claim that uncertainty is the better warning for lanthanide compounds was not confirmed in a larger pre-registered test and is withdrawn. Aligning two density-functional references showed that one apparent pressure trend was an artefact of element offsets. All externally tested models share their training data, and the explanation of the failures needs a prospective test. A ranking of uncertainty methods under physical shift should be treated as a property of the dataset until it is tested on data generated in a different way.
:::

# 1. Introduction

**The problem.** Universal machine-learned interatomic potentials (uMLIPs) such as MACE-MP-0 [12], CHGNet [13], ORB-v3 [10] and MatterSim [9] are used for relaxation, screening and molecular dynamics without system-specific training. Their training data come mostly from near-ambient pressure. High pressure shortens interatomic contacts, changes bonding and stabilises phases that those data do not contain. Energy errors reach hundreds of meV/atom to several eV/atom at 150 GPa [1, 2], while phase stability is decided by enthalpy differences of a few to tens of meV/atom.

**What users rely on.** A user who cannot run density-functional theory (DFT) on every structure needs a warning signal: latent-space distance to the training data [17], the spread of an ensemble [4, 18], or a confidence head [10]. The usual evidence for such a signal is that it correlates with the error on a benchmark.

**Why correlation is not enough.** Under compression, errors grow with compression and depend on composition. Any quantity that tracks compression or composition will therefore correlate with the error. An uncertainty estimate earns its cost only if it adds information to what a user already has: the pressure, how far the structure is compressed, and the elements it contains.

**Why one benchmark is not enough.** A physical shift such as pressure does not arrive alone. Benchmarks also differ in chemistry, in how structures were generated, and in the DFT settings behind the labels. A comparison of warning signals made on one benchmark may describe that benchmark.

**What we did.** We compared uncertainty signals with compression strain and composition on a public benchmark of relaxed compressed crystals. We then froze the resulting statements as predictions and tested them on an independent dataset of chemical systems that appear in neither the training data nor the first benchmark. Most of the statements failed, and the failures are informative.

**Contributions.**

1. A pre-registered external test showing that the ranking of warning signals under compression does not transfer between datasets. Four of seven statements taken from the first benchmark were contradicted.
2. A comparison of latent distance, ensemble spread and strain for three MPtrj-trained potentials, in which ensemble spread is the most informative uncertainty signal wherever the training data cover the elements present.
3. A diagnosis of the failures: elements missing from the latent reference, not graded distance, carried most of the latent distance's external success.
4. A model-free alignment of two DFT references, which shows that one apparent pressure trend in uncertainty is an artefact of per-element offsets and another is not.
5. A caution for force uncertainty: at DFT-relaxed geometries the force error equals the model's own predicted force, so any force uncertainty must be compared with that free baseline.

We propose no new uncertainty or calibration method.

# 2. Related work

**Accuracy under pressure.** uMLIP benchmarks from 0 to 150 GPa report errors that grow with pressure and differ in sign between models [1, 2]. Errors are larger under compression than under extension [3]. Near equilibrium, uMLIPs are systematically too soft [22]. These studies evaluate accuracy, not uncertainty.

**Uncertainty for interatomic potentials.** Ensembles were compared under lattice strain for system-specific potentials [4]. Neural-network ensembles are often overconfident out of distribution [25], and single-model methods do not consistently outperform them [26]. Latent distances have been combined with conformal prediction [17], and extrapolation grades guide active learning [6, 27]. A heterogeneous ensemble of pretrained uMLIPs was proposed as a universal metric [18]. Other work treats misspecification [8], adsorption energies out of distribution [19] and criteria for judging uncertainty estimates [23]. EPIC scans uncertainty along isotropic volume changes and compares it with other uncertainty methods [5].

**Is uncertainty useful for decisions?** Sevi and Laulainen [28] evaluated MACE-MP, CHGNet and ORB-v3 for near-ambient materials discovery. Their latent novelty score separated datasets well but ranked error severity weakly, and better diagnostics did not automatically save DFT calculations. Mehdi *et al.* [29] report that a classifier trained on frozen embeddings flags unreliable predictions better than ensemble disagreement. We reach a conclusion close to that of [28] in a different regime, and we add physical baselines, a second DFT reference and an external test. We do not test trained classifiers of the kind proposed in [29].

**Calibration.** Split-conformal prediction gives coverage under exchangeability [14–16]. Extensions address covariate shift [20], conditioning on features [7] and risk control for DFT fallback [21]. Calibration conditional on an input feature such as pressure is a check of adaptivity [24].

# 3. Research questions and hypotheses

| | Question | Statement tested |
|---|---|---|
| RQ1 | Does uncertainty rank errors better than compression strain? | Strain beats latent distance (from v9 of this preprint; tested on new models, then on new data) |
| RQ2 | Does the answer depend on the uncertainty type or the model? | Latent distance and ensemble spread behave alike (tested in E013) |
| RQ3 | Do the conclusions transfer to unseen chemical systems? | Seven statements V1–V7 fixed in advance (E014) |
| RQ4 | Is uncertainty the better warning for lanthanide compounds? | Strain from the model alone against latent distance (E018) |
| RQ5 | Do conclusions depend on the DFT reference? | Pressure trends survive per-element alignment (E010, E017) |
| RQ6 | Do the signals save DFT calculations, and for which targets do they work? | Budget curves; energy, force and pressure errors (E014–E016) |

# 4. Materials and methods

## 4.1 Data

**Table 1.** Datasets.

| Dataset | Structures used | Pressure | Structure type | DFT reference | Role |
|---|---|---|---|---|---|
| Alexandria high-pressure benchmark [1] | 64,085 (9,155 materials) | 0–150 GPa, seven values | DFT-relaxed, 1–6 atoms | VASP PBE | development and main comparison |
| WBM-MatPES high-pressure sets [2] | 38,219 | 25–150 GPa | re-relaxed, **same materials** | VASP PBE, MatPES settings, no Hubbard *U* | second reference |
| OpenCSP [30] | 9,500 (5,000 test) | 0–100 GPa | snapshots of random-search relaxations, 8–32 atoms | ABACUS PBE, norm-conserving, no spin, no *U* | external validation |

- **Alexandria** was split 40/20/40 by chemical system into calibration, validation and test sets, with no shared system. Comparisons use the 21,840 compressed test structures (3,193 chemical systems).
- **OpenCSP** was filtered to remove every chemical system present in MPtrj (the training set of the models) or in the Alexandria benchmark. One structure was drawn per remaining chemical system: 5,000 for testing, 2,000 for development and 2,500 at |*P*| ≤ 10 GPa for fitting reference offsets. Test and development sets are balanced over five pressure bins and over the two chemistry classes, so pooled values are design-weighted and do not represent the natural mix. The archive contains 1,195,867 structures, whereas the paper states 1,522,206; the difference is unexplained.
- **Chemistry classes.** Compounds containing La–Lu are called lanthanide, all others non-lanthanide.

## 4.2 Models and signals

**Table 2.** Models.

| Model | Training data | Signal studied | Evaluated on |
|---|---|---|---|
| MACE-MP-0 medium [12] | MPtrj [13] | latent distance | all datasets |
| MACE-MP-0 small | MPtrj | latent distance | Alexandria, OpenCSP |
| CHGNet 0.3.0 [13] | MPtrj | latent distance | Alexandria, OpenCSP |
| MACE-MP-0 small, medium and large | MPtrj | ensemble spread | Alexandria, OpenCSP |
| ORB-v3 conservative-inf-omat [10] | OMat24 [11] | confidence head | Alexandria |
| MatterSim v1 5M [9] | MPtrj, Alexandria, proprietary | none (accuracy reference) | Alexandria |

- **Latent distance, *u*.** For each atom, the mean Euclidean distance from its descriptor to the five nearest same-element descriptors among 5,000 MPtrj frames; *u* is the maximum over atoms. An element with fewer than five reference atoms gives *u* = ∞, ranked as most uncertain.
- **Ensemble spread.** The standard deviation of the energy per atom over MACE-MP-0 small, medium and large. They differ in size and training run and share their training data, so this is not a matched deep ensemble.
- **Confidence head.** ORB-v3's predicted force-error bin, averaged over atoms.
- **Compression strain, *S*<sub>DFT</sub> = 1 − *V*(*P*)/*V*(0),** from the DFT volumes of the same material. A user does not have it.
- **Model strain, *S*<sub>iso</sub> = 1 − *V*/*V*<sub>0</sub>,** where *V*<sub>0</sub> is the volume at which the model's own pressure vanishes when the cell is scaled isotropically. It needs about five model evaluations, no labels and no relaxation. On 600 Alexandria calibration structures its rank correlation with *S*<sub>DFT</sub> was 0.89–0.90.
- **Composition lookup.** The mean error of labelled structures that share an element, at the same pressure. It needs DFT labels and is a reference for information content, not a competitor.

## 4.3 Errors and reference alignment

Energy errors are |Δ*E*| per atom at the DFT geometry. Force error is the root-mean-square error over atoms, and pressure error is the difference between model and DFT pressure.

OpenCSP energies come from a different code and settings. We removed per-element offsets fitted by Huber regression to the 2,500 low-pressure structures, so errors caused by compression are not absorbed. Huber was named primary in advance, and three other estimators are reported. Force and pressure errors need no alignment.

For the two Alexandria references, offsets were fitted to the difference between the **DFT labels** of the same materials. No model output enters. Version 9 of this preprint fitted them to differences of model errors, which made one conclusion depend on the estimator.

# 5. Experimental protocols and evidential status

**Table 3.** Status of each analysis. Protocol and code were committed before the corresponding outcomes existed for every row marked pre-registered.

| Analysis | Status | Data |
|---|---|---|
| **E014** external validation, seven decisions | **Pre-registered, confirmatory** | OpenCSP, never used before |
| E018 lanthanide test, two decisions | Pre-registered, informed by earlier results | Alexandria test split (reused) |
| E013 further models, nine decisions | Pre-registered, exploratory | Alexandria test split (reused) |
| E010 second reference, five decisions | Pre-registered replication, informed by earlier results | WBM-MatPES labels on materials seen before |
| E004 calibration at unseen pressures | Pre-registered after exploration | Alexandria |
| E015 budgets, E016 targets | Exploratory | Alexandria test split (reused) |
| E017 reference alignment; all diagnostics of E014 | Post hoc | as stated |

Model scoring was label-blind: scoring scripts read geometry only, and labels were joined in analysis code committed earlier. Each pre-registered analysis was run once. Two software faults occurred before any affected output existed and are logged. All earlier analyses of this project, including negative ones, are kept in the Supplementary Information.

# 6. Statistical methods

- **Ranking.** Spearman correlation between a signal and the error *within* each pressure (or 20 GPa bin), averaged over pressures. Pooled correlations would reward any signal that recognises pressure.
- **Incremental value.** Linear models on within-pressure ranks, fitted on calibration or development data and evaluated on test data. The gain from adding a signal is called meaningful if it is at least 0.05 with an interval above zero, a threshold fixed before the analyses.
- **Uncertainty of estimates.** Bootstrap over chemical systems (300–4,000 resamples), with paired differences on the same resamples. Intervals are 95% unless marked *adjusted*, which means Bonferroni-corrected over the decisions of that protocol. Intervals of fitted models are conditional on the fit.
- **Verdicts.** "Supported" or "contradicted" requires the adjusted interval to lie on one side of the threshold; otherwise the result is "inconclusive".
- **Budget.** Structures are ranked at each pressure and the top fraction is sent to DFT. We report the share of structures needed to find 80% of failures. Random selection needs 80%.
- **Multiplicity.** Exploratory and post hoc intervals are not corrected.
- **Independent check.** Headline numbers of the earlier work and the main E014 and E018 point estimates were recomputed with scripts that import no project code.

# 7. Results

## 7.1 Primary findings: the external test (E014)

On Alexandria, energy errors grow with pressure (MACE-MP-0 medium: 31 meV/atom at 0 GPa, 2,018 at 150 GPa; Supplementary Information). Strain ranked these errors better than latent distance. We turned this and related results into seven statements and tested them on OpenCSP.

**Table 4.** Pre-registered decisions on 5,000 structures of chemical systems absent from MPtrj and Alexandria. Estimates are differences in mean within-bin Spearman correlation unless stated; intervals are adjusted for seven decisions.

| ID | Statement | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| V1 | Latent distance is weak (< 0.30) for non-lanthanide compounds | correlation 0.38 [0.33, 0.43] | **contradicted** |
| V2 | Strain beats latent distance, non-lanthanide | −0.44 [−0.52, −0.35] | **contradicted** |
| V3 | Latent distance beats strain, lanthanide | strain − latent −0.40 [−0.48, −0.32] | supported |
| V4 | Latent distance adds meaningfully beyond strain | +0.33 [0.28, 0.38] | supported |
| V5 | Strain beats latent distance for force errors | −0.22 [−0.27, −0.16] | **contradicted** |
| V6 | Latent distance catches more of the worst 1% than strain | recall −0.06 [−0.18, +0.02] | inconclusive |
| V7 | Ensemble spread beats latent distance | −0.15 [−0.20, −0.10] | **contradicted** |

Four of seven statements were contradicted (Table 4, Fig. 1). Model strain had no ranking value on OpenCSP (−0.05). For the whole sample, the order of the signals was the same under all four offset estimators and for force errors, which need no offset. It was also the same for cells of 8–10, 11–14 and more than 14 atoms. CHGNet behaved in the same way (latent distance 0.43, strain −0.01).

V6 was uninformative by design. A quarter of the structures share an infinite latent distance, and the frozen code assigns ties their average rank, so none of them could enter the top decile. Section 7.5 reports the same quantity with random tie-breaking.

![](../figures/figE_external.png)
**Figure 1.** External validation on OpenCSP. (a, b) Within-bin rank correlation with the energy error of MACE-MP-0 medium, 500 structures per bin and class. (c) Mean correlation with and without structures that contain noble gases (post hoc).

## 7.2 Why the statements failed (post hoc)

**Noble gases carry the latent distance's success.** He, Ne, Ar and Kr occur in fewer than 200 of 1.58 million MPtrj frames each and in none of the 5,000 reference frames, so structures containing them receive an infinite latent distance. They make up 25% of the external sample, because requiring unseen chemical systems favours them. Their median error is 0.56 eV/atom, against 0.18 for other structures. A yes/no flag for a missing element reaches a correlation of 0.39 on its own, slightly more than the full latent distance (0.36).

**Table 5.** Mean within-pressure Spearman correlation with the energy error of MACE-MP-0 medium. Exploratory or post hoc, except the first three values of the middle column. The lookup was fitted on calibration data for Alexandria and cross-fitted within the test set for OpenCSP.

| Signal | Alexandria, all (21,840) | OpenCSP, all (5,000) | OpenCSP, no noble gas (3,743) |
|---|---|---|---|
| Latent distance | 0.38 | 0.36 | 0.14 [0.11, 0.18] |
| Compression strain | 0.48 (DFT volumes) | −0.05 (model) | 0.10 (model) |
| Ensemble spread | 0.52 | 0.21 | **0.31** |
| Missing-element flag, then ensemble spread | 0.50 | **0.46** | **0.31** |
| Composition lookup (needs labels) | 0.47 | 0.45 | 0.26 |

Without noble gases, latent distance is weak in both chemistry classes (0.13 and 0.15), as on Alexandria. Ensemble spread is the best signal again (+0.17 [0.13, 0.20] over latent distance). Once strain and ensemble spread are known, latent distance adds nothing (+0.002).

**Strain does not recover.** Its advantage on Alexandria is not explained by familiar chemistry: there it works for systems absent from MPtrj (0.42 and 0.46 in the two classes) nearly as well as for those present (0.52 in both). Residual forces do not explain it either, because strain fails even in the quartile of OpenCSP structures closest to equilibrium. A plausible reason, which we did not test, is that Alexandria compresses the same relaxed material step by step, so compression dominates its errors. OpenCSP structures come from random search and have sizeable errors even at 0–20 GPa (median 0.13 eV/atom), with other causes.

**Ensemble spread misses shared ignorance.** All three MACE models saw almost no noble-gas data and can agree on a wrong answer. The missing-element flag covers this blind spot. Combined, the two rank errors at 0.46 on OpenCSP and 0.50 on Alexandria, the only label-free signal studied that works on both (+0.10 [0.08, 0.12] and +0.13 [0.10, 0.15] over latent distance). On Alexandria it is only marginally better than strain (+0.03 [0.00, 0.04]). The rule was formed after seeing the data and needs a prospective test.

## 7.3 Secondary findings: other models and an ensemble on Alexandria (E013)

**Table 6.** Pre-registered exploratory comparison on Alexandria, 25–150 GPa. Intervals adjusted for nine decisions.

| Model and signal | Class | Signal | Strain | Strain − signal [adjusted interval] | Verdict |
|---|---|---|---|---|---|
| CHGNet, latent distance | non-lanthanide | 0.45 | 0.58 | +0.13 [0.08, 0.17] | strain better |
| | lanthanide | 0.45 | 0.54 | +0.09 [0.06, 0.12] | strain better |
| MACE small, latent distance | non-lanthanide | 0.31 | 0.46 | +0.15 [0.08, 0.21] | strain better |
| | lanthanide | 0.41 | 0.39 | −0.03 [−0.06, 0.01] | inconclusive |
| MACE ensemble, spread | non-lanthanide | 0.51 | 0.46 | −0.05 [−0.09, −0.004] | signal better |
| | lanthanide | 0.55 | 0.51 | −0.04 [−0.08, −0.01] | signal better |

- **The type of uncertainty matters more than the model.** Strain beat latent distance in three of four comparisons, while ensemble spread beat strain in both classes (Fig. 2).
- **Beyond strain,** ensemble spread added +0.10 [0.08, 0.12], latent distance +0.06 for MACE small and +0.004 for CHGNet.
- **How the ensemble works (post hoc).** When one model is judged only by the disagreement of the *other two*, the signal is worse than strain (0.31–0.34 against 0.42–0.48). The ensemble therefore shows when this model departs from the others. It does not measure an intrinsic difficulty of the structure.

![](../figures/figA_models.png)
**Figure 2.** Uncertainty against compression strain (DFT volumes) for three models and one ensemble on Alexandria (E013). Bars: 95% intervals. The ensemble is judged on the error of its mean prediction. MACE medium is the comparison case from earlier work.

## 7.4 Secondary findings: lanthanide compounds (E018)

Version 9 of this preprint reported, from 120 materials, that latent distance was the better warning for lanthanide compounds when strain comes from the model. With 1,777 lanthanide materials and a strain measure that needs no relaxation, **strain was better in both classes**: +0.10 [0.07, 0.14] for lanthanide and +0.21 [0.14, 0.27] for non-lanthanide compounds (Fig. 3). We withdraw the earlier claim. The earlier strain measure relied on full relaxations, some of which collapsed.

Two results limit the new one. After removing per-element error offsets, the lanthanide difference becomes −0.04 [−0.07, −0.01], so part of strain's advantage is element-dependent bias. On OpenCSP, latent distance was better than strain for lanthanide compounds (V3; −0.09 [−0.15, −0.04] without noble gases). We therefore make no general statement about lanthanide compounds.

![](../figures/figF_lanthanide.png)
**Figure 3.** Latent distance, model strain and DFT strain on Alexandria (E018; one material per chemical system).

## 7.5 Exploratory findings

**Selecting structures for DFT (E014 secondary, E015; Fig. 4).**

**Table 7.** Share of structures that must be sent to DFT to find 80% of failures. Random selection: 0.80.

| Data | Failure | Prevalence | Latent distance | Strain | Ensemble spread | Flag, then ensemble |
|---|---|---|---|---|---|---|
| Alexandria | > 100 meV/atom | 56% | 0.70 | 0.69 | – | – |
| Alexandria | > 1 eV/atom (≥ 75 GPa) | 17% | 0.35 | 0.35 | – | – |
| Alexandria | worst 5% | 5% | 0.23–0.25 | 0.32–0.33 | 0.12 | 0.13 |
| OpenCSP | > 100 meV/atom | 74% | 0.76 | 0.82 | 0.78 | 0.75 |
| OpenCSP | > 1 eV/atom | 13% | 0.70 | 0.95 | 0.77 | 0.47 |
| OpenCSP | worst 5% | 5% | 0.88 | 0.96 | 0.65 | 0.50 |

- For moderate failures no signal saves much, because most compressed structures fail.
- For severe failures, savings by latent distance and strain on Alexandria vanish on OpenCSP.
- Ensemble spread keeps part of its value. Its top decile contains 42% of the worst 1% on OpenCSP, against 6% for latent distance and for strain (50 events; random tie-breaking).
- The 96% recall of errors above 10 eV/atom by latent distance, reported in version 9, is specific to MACE medium on Alexandria. Of those 185 events, 183 occur at 125–150 GPa.
- We report shares of structures, not computing time, because DFT timings are not available.

![](../figures/figB_budget_alexandria.png)
**Figure 4.** Failures found against DFT budget for MACE-MP-0 medium on Alexandria (E015, exploratory).

**Force and pressure errors (E016).** ORB-v3's confidence head ranks its force errors well (0.58) and its energy errors not at all (−0.01). Energy and force uncertainty are not interchangeable. The practical value is limited, however. At DFT-relaxed geometries the DFT forces are close to zero (median 0.001 eV/Å), so the force error *is* the model's predicted force (rank correlation 1.00, checked for MACE small), which a user can read directly. On the unrelaxed OpenCSP structures, the size of the model's own forces ranks MACE's force errors at 0.76, against 0.24 for latent distance.

## 7.6 Replication and sensitivity: the DFT reference (E010, E017)

The pre-registered replication on WBM-MatPES labels (E010) found that latent distance ranks errors better at 150 than at 25 GPa in both chemistry classes. The non-lanthanide rise was absent under Alexandria labels for the same materials. Aligning the two sets of DFT labels element by element explains this (Fig. 5):

- **Non-lanthanide compounds:** the rise of +0.25 and +0.35 in the two fitting directions falls to −0.04 [−0.12, 0.03] and 0.00 [−0.08, 0.07]. It is an offset artefact under all five estimators.
- **Lanthanide compounds:** the rise stays at +0.27 [0.22, 0.32] and +0.32 [0.26, 0.38] under all five estimators. The estimator dependence reported in version 9 came from fitting offsets to model errors.
- **Remaining disagreement:** about 12 meV/atom for non-lanthanide and 90 meV/atom for lanthanide compounds at 150 GPa (medians). The latter exceeds the energy differences that decide phase stability.

![](../figures/figC_reference.png)
**Figure 5.** Change in the ranking ability of latent distance from 25 to 150 GPa under two DFT references and five ways of aligning them (E017, post hoc). Bars: 95% intervals.

## 7.7 Calibration

On Alexandria, 90% intervals pooled over pressure covered only 85% at 150 GPa, and calibration at each pressure restored nominal coverage. Intervals did not transfer between the two DFT references (coverage 38–84%). On OpenCSP, intervals calibrated on Alexandria covered 70–90% when scaled by latent distance and 26–78% at constant width. Calibration at unseen pressures succeeded for one of two models (E004). Details are in the Supplementary Information.

# 8. Discussion

**What uncertainty captures.** Latent distance mainly encodes composition. On Alexandria, the elements present explain about half of its variance. On OpenCSP, its success came from elements missing from its reference set, which a user can check without a model. Within covered chemistry it was a weak signal on both datasets. Sevi and Laulainen [28] report the same weakness near ambient pressure.

**What it fails to capture.** Latent distance did not reliably find the worst errors outside the dataset on which that ability was first seen. Ensemble spread did better, but members trained on the same data can agree on a wrong answer, as they did for noble gases.

**What compression strain explains.** On Alexandria, where each material is compressed step by step from its relaxed state, strain explains much of the error. It is a property of that design as much as of the models. For structures from random search, strain is not a useful warning. The recommendation of version 9, to check compression before trusting uncertainty, should not be applied outside settings like Alexandria.

**Why references change conclusions.** Two PBE calculations can differ by element-dependent constants. These constants are invisible in relative energies, yet they reorder absolute errors and can create or hide trends. Offsets should be fitted between labels and not between model errors.

**Is failure detection practical?** Not yet with these signals. Moderate errors are too common for ranking to help. For severe errors, the one rule that worked on both datasets was formed after the fact. Until it is tested prospectively, we regard it as a hypothesis: *first recompute any structure containing an element that the training data barely cover, then rank the rest by ensemble spread.*

**Do the findings generalise across architectures?** The advantage of ensemble spread over latent distance held on Alexandria, and on OpenCSP only where the training data cover the elements. The models tested share their training data, so this is limited evidence. We make no claim about uMLIPs in general.

**For evaluation practice.** A ranking of uncertainty methods on one dataset should be read as a statement about that dataset. We suggest that evaluations under physical shift (i) include at least two datasets that differ in how structures were generated, (ii) report results with and without elements absent from the training data, (iii) compare with free baselines such as element coverage, strain and the model's own forces, and (iv) fix statements on one dataset before testing them on the other.

# 9. Limitations

- **Models.** All models scored on external data were trained on MPtrj. ORB-v3 was not run on OpenCSP, and no uncertainty method was tested on a model with different training data there. The ensemble has three members of different size and is not a matched deep ensemble. Trained reliability classifiers [29] and last-layer methods were not compared.
- **Latent reference.** Infinite distances follow from a reference of 5,000 frames and five neighbours. A larger reference would contain some noble-gas atoms. We did not test this sensitivity.
- **Post hoc explanations.** The noble-gas diagnosis, the missing-element rule and the reference alignment were developed after seeing results.
- **External reference.** OpenCSP labels use another code, no spin polarisation and no Hubbard *U*. The alignment residual at low pressure has a median of 122 meV/atom, which includes model error. Force results need no alignment and agree.
- **External sampling.** Requiring unseen chemical systems over-represents noble gases. Pressure bins and classes were balanced by design, so values do not describe a natural mix. The structures come from random search only.
- **Differences between the datasets are confounded.** They differ in chemistry, cell size, structure generation, pressure range and reference together. We excluded two explanations and did not isolate the cause.
- **Strain measures differ.** Alexandria comparisons of several models use DFT volumes, and OpenCSP uses model strain. Model strain assumes isotropic compression. On Alexandria the two agree (rank correlation 0.81–0.93), and E018 uses model strain there too.
- **Training-data overlap.** Alexandria contains chemical systems present in MPtrj. At least 13.8% of its materials are starting structures in ORB-v3's training data.
- **Geometry.** Errors are evaluated at given geometries, not after relaxation by the model. Phase transitions, phonons and dynamics are not covered.
- **Cells and pressures.** Alexandria cells have at most six atoms and pressures in steps of 25 GPa. OpenCSP cells have 8–32 atoms and reach 100 GPa.
- **Statistics.** The Alexandria test split was used repeatedly, and only E014 is free of this. Multiplicity is controlled within, not across, protocols. The V6 decision rule was flawed. Offset uncertainty is not propagated into the intervals. Protocols were frozen with version-control tags and not in an external registry.
- **Lanthanide compounds.** Both Alexandria references are PBE, and neither is a ground truth for 4*f* electrons. No higher-level calculation was possible with the resources available.
- **Review.** No human domain expert has reviewed this work.

# 10. Reproducibility and data availability

The Alexandria benchmark, WBM-MatPES, OpenCSP, MPtrj and OMat24 are public. Code, protocols, the experiment registry and result files for version 9 are at https://github.com/Anushrutghi/pressure-blind-uq. The extension reported here (E013–E018), with its tagged protocols, is in the project repository and will be released there. Per-structure predictions are **not yet public** and will be deposited before submission. Checkpoint hashes, package versions and commands are in the Supplementary Information. A rerun in a clean environment has not been done.

# 11. Use of AI tools

This work was carried out with extensive assistance from an AI coding and writing assistant (Anthropic's Claude, used through Claude Code). At the author's direction, the assistant proposed and wrote the protocols of the extension, wrote and ran the analysis code, interpreted the results, and drafted this text and the figures. Reviews and numerical audits mentioned in this project were performed by instances of the same assistant. They are not human peer review. The author set the research question and goals and takes responsibility for the content.

# 12. Conclusion

Under compression, the ranking of warning signals for universal interatomic potentials depended on the dataset. Strain was stronger than latent distance on relaxed crystals compressed step by step and had no value on structures from random search. Latent distance was weak within covered chemistry on both, and its external success came from elements missing from its reference. Ensemble spread was the most informative uncertainty signal where the training data cover the elements present. Most statements that held on the first dataset failed a pre-registered test on the second. A benchmark result for an uncertainty method should therefore be treated as a hypothesis until it has been tested on data generated in a different way.

# Supplementary Information

A separate file contains full results of E013–E018, the complete Supplementary Information of version 9, and the history of protocol deviations.

# References

1. A. Loew, J. Schmidt, S. Botti, M. A. L. Marques. Universal machine learning potentials under pressure. *J. Phys. Mater.* 9, 015010 (2026), doi:10.1088/2515-7639/ae2ba8; arXiv:2508.17792.
2. P.-P. De Breuck, T. H. B. da Silva, A. Loew, S. Botti, M. A. L. Marques. Pressure-transferable universal machine-learning potentials: the WBM-MatPES benchmark and Tuga-FF. arXiv:2610.14891 (2026).
3. H. Du, D. Lv, B. Zhang, Y. Ren, F. Yu, X. He, *et al.* Understanding compression–extension error asymmetry in universal machine-learning interatomic potentials. arXiv:2610.24514 (2026).
4. Y. Kurniawan, M. Wen, E. B. Tadmor, M. K. Transtrum, *et al.* Comparative study of ensemble-based uncertainty quantification methods for neural network interatomic potentials. *Mach. Learn.: Sci. Technol.* (2026), doi:10.1088/2632-2153/ae9fb4; arXiv:2508.06456.
5. T. Su, M. Li, S. Hu, T.-Y. Zhang. EPIC: Differentiable energy–force consistent uncertainty quantification and propagation for machine-learned interatomic potentials. arXiv:2611.00942 (2026).
6. Y. Lysogorskiy, A. Bochkarev, R. Drautz. A latent-space extrapolation grade built into graph atomic cluster expansion foundation potentials. arXiv:2609.40060 (2026).
7. C. H. Ho, C. Ortner, Y. Wang. Flexible uncertainty calibration for machine-learned interatomic potentials. arXiv:2510.00721 (2025).
8. D. Perez, A. P. A. Subramanyam, I. Maliyov, T. D. Swinburne. Uncertainty quantification for misspecified machine learned interatomic potentials. arXiv:2502.07104 (2025).
9. H. Yang, C. Hu, Y. Zhou, X. Liu, Y. Shi, J. Li, *et al.* MatterSim: A deep learning atomistic model across elements, temperatures and pressures. arXiv:2405.04967 (2024).
10. B. Rhodes, S. Vandenhaute, V. Šimkus, J. Gin, J. Godwin, T. Duignan, *et al.* Orb-v3: atomistic simulation at scale. arXiv:2504.06231 (2025).
11. L. Barroso-Luque, M. Shuaibi, X. Fu, B. M. Wood, M. Dzamba, M. Gao, *et al.* Open Materials 2024 (OMat24) inorganic materials dataset and models. arXiv:2410.12771 (2024).
12. I. Batatia, P. Benner, Y. Chiang, A. M. Elena, D. P. Kovács, J. Riebesell, *et al.* A foundation model for atomistic materials chemistry. arXiv:2401.00096 (2023).
13. B. Deng, P. Zhong, K. Jun, J. Riebesell, K. Han, C. J. Bartel, G. Ceder. CHGNet as a pretrained universal neural network potential for charge-informed atomistic modelling. *Nat. Mach. Intell.* 5, 1031–1041 (2023), doi:10.1038/s42256-023-00716-3; arXiv:2302.14231.
14. J. Lei, M. G'Sell, A. Rinaldo, R. J. Tibshirani, L. Wasserman. Distribution-free predictive inference for regression. arXiv:1604.04173 (2016).
15. R. Dunn, L. Wasserman, A. Ramdas. Distribution-free prediction sets for two-layer hierarchical models. arXiv:1809.07441 (2018); accepted to *J. Am. Stat. Assoc.*
16. A. N. Angelopoulos, S. Bates. A gentle introduction to conformal prediction and distribution-free uncertainty quantification. arXiv:2107.07511 (2021).
17. Y. Hu, J. Musielewicz, Z. Ulissi, A. J. Medford. Robust and scalable uncertainty estimation with conformal prediction for machine-learned interatomic potentials. arXiv:2208.08337 (2022).
18. K. Liu, Z. Wei, W. Gao, P. Dey, M. H. F. Sluiter, F. Shuang. Heterogeneous ensemble enables a universal uncertainty metric for atomistic foundation models. arXiv:2507.21297 (2025).
19. S. P. Schmid, T. Setzer, M. Scheurer. Towards out-of-distribution uncertainty quantification for machine-learned interatomic potentials via pre-training. arXiv:2610.41801 (2026).
20. R. J. Tibshirani, R. Foygel Barber, E. J. Candès, A. Ramdas. Conformal prediction under covariate shift. arXiv:1904.06019 (2019).
21. K. Ryu, Y. J. Jung, S. P. Ong, C. Donnat, Y. S. Meng. Risk-controlled DFT selection for machine-learned interatomic potentials. arXiv:2610.19630 (2026).
22. B. Deng, Y. Choi, P. Zhong, J. Riebesell, S. Anand, Z. Li, K. Jun, K. A. Persson, G. Ceder. Systematic softening in universal machine learning interatomic potentials. *npj Comput. Mater.* (2025), doi:10.1038/s41524-024-01500-6; arXiv:2405.07105.
23. K. Tran, W. Neiswanger, J. Yoon, Q. Zhang, E. Xing, Z. W. Ulissi. Methods for comparing uncertainty quantifications for material property predictions. *Mach. Learn.: Sci. Technol.* 1, 025006 (2020), doi:10.1088/2632-2153/ab7e1a; arXiv:1912.10066.
24. P. Pernot. Calibration in machine learning uncertainty quantification: beyond consistency to target adaptivity. arXiv:2309.06240 (2023).
25. L. Kahle, F. Zipoli. On the quality of uncertainty estimates from neural network potential ensembles. *Phys. Rev. E* 105, 015311 (2022), doi:10.1103/PhysRevE.105.015311; arXiv:2108.05748.
26. A. R. Tan, S. Urata, S. Goldman, J. C. B. Dietschreit, R. Gómez-Bombarelli. Single-model uncertainty quantification in neural network potentials does not consistently outperform model ensembles. *npj Comput. Mater.* (2023), doi:10.1038/s41524-023-01180-8; arXiv:2305.01754.
27. E. V. Podryabinkin, A. V. Shapeev. Active learning of linearly parametrized interatomic potentials. *Comput. Mater. Sci.* 140, 171–180 (2017), doi:10.1016/j.commatsci.2017.08.031; arXiv:1611.09346.
28. H. Sevi, J. E. M. Laulainen. Diagnostic accuracy is not deployment value: decision-aligned reliability evaluation for foundation MLIPs in materials discovery. arXiv:2611.30066 (2026).
29. S. Mehdi, I. Cho, O. Isayev. Knowing when to trust machine-learned interatomic potentials. arXiv:2605.00640 (2026).
30. Y. Wang, X. Wang, Z. Wang, J. Wu, J. Lv, H. Wang. OpenCSP: a deep learning framework for crystal structure prediction from ambient to high pressure. arXiv:2509.10293 (2025).
