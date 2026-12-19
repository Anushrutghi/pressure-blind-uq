---
title: "Disagreement Between Architectures Warns of Failure in Universal Interatomic Potentials Under Compression: Prospective Tests on Two External Datasets"
authors: "Anushrut Ghimire"
affiliation: "Independent researcher"
date: "December 2026 · Preprint, version 11 · Code: <a href='https://github.com/Anushrutghi/pressure-blind-uq'>github.com/Anushrutghi/pressure-blind-uq</a>"
keywords: "universal machine-learned interatomic potentials · uncertainty quantification · high-pressure materials science · distribution shift · model disagreement · prospective validation"
---

::: abstract
Universal machine-learned interatomic potentials lose accuracy under compression, and users rely on uncertainty signals to find unreliable predictions. Such signals are usually judged on one benchmark. We tested whether they survive a change of chemistry, structure type and density-functional reference, with statements fixed before the corresponding models were run. Four of seven statements drawn from a benchmark of relaxed crystals (0–150 GPa) were contradicted on random-search structures from OpenCSP. Compression strain lost its value, and latent distance mostly detected elements missing from its reference. For a model trained on different data, strain again had no value and latent distance was weak wherever its reference covered the elements. The disagreement between two architectures, MACE-MP-0 and CHGNet, was more robust. With 10% of structures sent to density-functional theory, it found 52% of severe errors on new OpenCSP systems and 52% on OMat24, against 24% and 41% for a three-member ensemble of one architecture. Its advantage in ranking all errors was established on OpenCSP only. A first decision rule for accepting predictions failed its validation criterion on both datasets. A revised rule that includes the disagreement was frozen and tested on 3,000 further OpenCSP structures. It accepted 61% of them; 4.8% of the accepted predictions had errors above 0.5 eV/atom, against 25% in the whole sample, and 3 of 349 errors above 1 eV/atom were accepted. The rule needs about 1,000 labelled structures from the target source, and its value was not shown for other generators. Reliability under compression is conditional on the source of the structures and should be tested on that source before predictions are accepted.
:::


# 1. Introduction

Universal machine-learned interatomic potentials (uMLIPs) such as MACE-MP-0 [12], CHGNet [13], ORB-v3 [10] and MatterSim [9] are used for relaxation, screening and molecular dynamics without system-specific training. Their training data come mostly from near-ambient pressure. Compression shortens interatomic contacts, changes bonding and stabilises phases that those data do not contain. Energy errors reach hundreds of meV/atom to several eV/atom at 150 GPa [1, 2], while phase stability is decided by enthalpy differences of a few to tens of meV/atom.

A user who cannot run density-functional theory (DFT) on every structure needs to know which predictions to trust. Three kinds of help are on offer: signals that rank predictions by risk, such as latent distance [17], ensemble spread [4, 18] or a confidence head [10]; calibration, which turns a signal into an error interval [14–17]; and decision rules, which send selected structures to DFT [21]. Each is usually judged on data that resemble the data used to build it.

Compression is a setting in which that resemblance breaks. A change of pressure rarely arrives alone: chemistry, the way structures were generated, and the DFT settings behind the labels often change with it. A warning signal may then fail for several reasons, and a good score on one benchmark does not say which of them were tested.

This paper asks when warnings can be trusted under compression. It addresses three linked questions.

- **Detection.** Which signals find the structures with large errors, and does the answer survive a change of chemistry, pressure, structure type or DFT reference?
- **Calibration.** Do error intervals keep their coverage under the same changes, and what does it take to restore it?
- **Decision.** Can a rule that is developed on known data, frozen, and then applied to new data tell a user which structures to accept, which to review and which to recompute?

The central hypothesis is that reliability is conditional: a signal, an interval or a rule is trustworthy only within the chemical coverage, compression regime, structure-generation method and reference for which it has been tested.

Statements were fixed in advance wherever possible. Protocols, samples and analysis code were committed and tagged before the corresponding models were run, and each frozen analysis was run once. This matters here because our own earlier conclusions did not survive it: four of seven statements drawn from a first benchmark were contradicted on external data, and the first version of our decision rule failed its validation criterion.

**Contributions.**

1. A prospective test on two external datasets showing that disagreement between two architectures finds more severe errors under compression than an ensemble of one architecture.
2. A decision rule for accepting predictions without DFT that failed in its first form, was corrected, and passed a test on new chemical systems from the same generator. Its limits are measured.
3. A pre-registered demonstration that rankings of warning signals do not transfer between datasets, with a diagnosis: latent distance mostly detects missing elements, for two sets of training data.
4. A measurement of how calibrated error intervals fail under the same changes, and of how many local labels restore them.

# 2. Related work

**Accuracy under pressure.** Benchmarks from 0 to 150 GPa report errors that grow with pressure and differ in sign between models [1, 2]. Errors are larger under compression than under extension [3]. Near equilibrium, uMLIPs are systematically too soft [22]. These studies evaluate accuracy and not uncertainty.

**Uncertainty signals.** Ensembles were compared under lattice strain for system-specific potentials [4]. Neural-network ensembles are often overconfident out of distribution [25], and single-model methods do not consistently outperform them [26]. Latent distances have been combined with conformal prediction [17], and extrapolation grades guide active learning [6, 27]. A heterogeneous ensemble of pretrained uMLIPs was proposed as a universal metric [18]; it ranked errors at 0.87 on OMat24, with validation sets that did not target compression. Chtchelkatchev *et al.* [33] used the disagreement between two architectures to choose structures for DFT when fine-tuning a potential for high-pressure Ca–Fe–Ni phases. We found no report there of how well the disagreement detects true errors, and no comparison with an ensemble of one architecture. An ensemble of uMLIPs trained on different functionals has been calibrated against experiments [31]. Other work treats misspecification [8], adsorption energies out of distribution [19], criteria for judging uncertainty estimates [23], and uncertainty along isotropic volume changes [5].

**Uncertainty for decisions.** Sevi and Laulainen [28] evaluated MACE-MP, CHGNet and ORB-v3 for near-ambient materials discovery. Their latent novelty score separated datasets well but ranked error severity weakly, and better diagnostics did not automatically save DFT calculations. Mehdi *et al.* [29] report that a classifier trained on frozen embeddings flags unreliable predictions better than ensemble disagreement.

The closest work to our decision framework is that of Ryu *et al.* [21]. They use conformal risk control to set one threshold above which molecular configurations go to DFT, so that the expected loss on the configurations kept stays bounded under exchangeability. Our question is different. We do not propose a new risk-control method. We ask whether a decision rule fitted under one combination of chemistry, pressure and generator still works under another, for inorganic crystals under compression, and we test this prospectively on two datasets.

**Calibration.** Split-conformal prediction gives coverage under exchangeability [14–16]. Extensions address covariate shift [20], conditioning on features [7] and sequential adaptation [32]. Calibration conditional on an input feature such as pressure is a check of adaptivity [24].

# 3. Experimental framework

## 3.1 Data

**Table 1.** Datasets.

| Dataset | Structures used | Pressure | Structure type | DFT reference | Role |
|---|---|---|---|---|---|
| Alexandria high-pressure benchmark [1] | 64,085 (9,155 materials) | 0–150 GPa, seven values | DFT-relaxed, 1–6 atoms | VASP, PBE | Development, baseline, calibration |
| WBM-MatPES high-pressure sets [2] | 38,219 | 25–150 GPa | Re-relaxed, same materials | VASP, PBE, MatPES settings, no Hubbard *U* | Change of reference |
| OpenCSP [30], sample 1 (E014) | 9,500 (5,000 test) | 0–100 GPa | Snapshots of random-search relaxations, 8–32 atoms | ABACUS, PBE, norm-conserving, no spin, no *U* | External test of signals; later, development of the rule |
| OpenCSP, sample 2 (E019) | 5,000 | 0–100 GPa | as above | as above | Prospective test of the warning rule; later, development |
| OpenCSP, sample 3 (E025) | 3,500 (3,000 test) | 0–100 GPa | as above | as above | **Prospective test of PRESSURE-GUARD** |
| OpenCSP, sample 4 (E028) | 4,000 (3,000 test) | 0–100 GPa | as above | as above | **Prospective test of the corrected acceptance rule** |
| OMat24 [11] (E024) | 6,500 (4,000 test) | 0–150 GPa | Rattled and strained crystals, at most 40 atoms | VASP, PBE with *U* | **Prospective test of PRESSURE-GUARD on a second dataset** |

No chemical system occurs in more than one OpenCSP sample, and none of the sampled OpenCSP or OMat24 systems occurs in Alexandria-HP, apart from the matched pairs of Section 6. About 8% of the OMat24 systems also occur in OpenCSP samples 1 and 2, on which the framework was developed; a sensitivity analysis leaves them out.

- **Alexandria** was split 40/20/40 by chemical system into calibration, validation and test sets.
- **OpenCSP.** Sample 1 contains only systems absent from MPtrj, the training set of the models. Sample 2 contains 2,500 such systems and 2,500 that are present. Samples 3 and 4 keep the natural mix. The public archive contains 1,195,867 structures, and the paper states 1,522,206. The difference, 326,339, equals the size that the paper gives for a subset of molecular-dynamics structures, and no folder of the archive carries such a label. We infer that this subset was not released.
- **OMat24** was sampled with 4,000 test, 500 calibration and 2,000 offset structures. Of the test structures, 76 contain an element without a usable offset (Section 3.6) and were left out, as were 7 calibration structures; 3,924 test structures were analysed. No OpenCSP test structure was lost in this way in samples 2 to 4. The dataset is close to the models' training data in DFT settings and far from it in structure type. Its parent crystals were drawn from the Alexandria PBE database, so it is a separate dataset with its own perturbations and DFT calculations, and not an independent source of crystal structures.

## 3.2 Models

The potential being judged is MACE-MP-0 medium [12] unless stated. MACE-MP-0 small and large complete a three-member ensemble. CHGNet 0.3.0 [13] and the same MACE architecture trained on OMat24 (MACE-OMAT-0 medium) test other training runs and other training data. ORB-v3 [10] was evaluated on Alexandria only, and MatterSim [9] serves as an accuracy reference there.

## 3.3 Signals

**Table 2.** Signals. None needs a DFT label for the structure in question.

| Signal | Definition | Cost relative to one prediction |
|---|---|---|
| Latent distance (*u*) | For each atom, mean distance from its descriptor to the five nearest same-element descriptors in 5,000 MPtrj frames; maximum over atoms. Infinite if the reference holds fewer than five atoms of an element | 1, plus a neighbour search |
| Missing-element flag | True if such an element is present | none |
| Ensemble spread | Standard deviation of the energy per atom over the three MACE models | 3 models |
| Atomic force disagreement | Standard deviation of the predicted force on each atom over the three models; largest atom, or mean | 3 models |
| Pressure spread | Standard deviation of the predicted pressure | 3 models |
| Cross-model disagreement | Absolute difference of the energies per atom of CHGNet and MACE medium, after per-element offsets between the two models are removed (fitted on low-pressure structures, without DFT labels) | 2 models |
| Model strain | 1 − *V*/*V*<sub>0</sub>, where the model's own pressure vanishes at *V*<sub>0</sub> under isotropic scaling | about 5 evaluations |
| Model pressure, model force | Predicted by the model being judged | 1 |

The members of the ensemble differ in size and training run and share their training data, so this is not a matched deep ensemble.

## 3.4 Errors and reference alignment

Energy errors are |Δ*E*| per atom at the DFT geometry. For OpenCSP and OMat24, which use other DFT settings than the training data, per-element offsets were fitted by Huber regression to separate low-pressure structures and removed. Errors caused by compression are therefore not absorbed. Force errors need no alignment.

We call an error above 0.5 eV/atom *large* and above 1 eV/atom *severe*. Both are far above the accuracy needed for phase stability. They mark predictions that are wrong, and an error below them is not a certificate of accuracy.

## 3.5 Statistical methods

- **Ranking.** Spearman correlation between signal and error *within* each pressure bin, averaged over bins. Pooled correlations would reward any signal that recognises pressure.
- **Failure detection.** Recall at a fixed share of structures sent to DFT, precision, false-alarm rate, area under the ROC curve and average precision.
- **Intervals.** Bootstrap over chemical systems with paired differences; 300 to 4,000 resamples. *Adjusted* intervals are Bonferroni-corrected over the decisions of a protocol.
- **Verdicts.** "Supported" or "contradicted" requires the adjusted interval to lie on one side of the threshold fixed in advance; otherwise the result is "inconclusive".
- **Independent check.** Main estimates were recomputed by scripts that import no project code. For the prospective tests these scripts were written before the results were read.

## 3.6 Definitions

Structure *s* has *n* atoms and element fractions *x*<sub>e</sub>. Model *m* predicts the energy *E*<sub>m</sub>, the atomic forces and the pressure.

**Offsets and error.** The per-atom difference *y* = (*E*<sub>DFT</sub> − *E*<sub>m</sub>)/*n* is fitted on separate low-pressure structures by a linear model in the element fractions, without intercept and with Huber loss. This gives offsets *c*<sub>e</sub>. The energy error is
<div class="eq"><p><i>e</i> = | <i>y</i> − Σ<sub>e</sub> <i>x</i><sub>e</sub> <i>c</i><sub>e</sub> |.&nbsp;&nbsp;&nbsp;(1)</p></div>
An element needs at least five fitting structures to receive an offset. Structures with an element below that number are left out of the analysis. On Alexandria *c*<sub>e</sub> = 0 unless stated.

**Latent distance.** With descriptor *z*<sub>i</sub> of atom *i* and N<sub>5</sub>(*i*) its five nearest reference descriptors of the same element,
<div class="eq"><p><i>u</i> = max<sub>i</sub> (1/5) Σ<sub>k∈N5(i)</sub> ‖<i>z</i><sub>i</sub> − <i>z</i><sub>k</sub>‖,&nbsp;&nbsp;&nbsp;(2)</p></div>
and *u* = ∞ if the reference holds fewer than five atoms of an element in *s*.

**Ensemble spread.** The sample standard deviation over the three MACE models, with mean energy *Ē*:
<div class="eq"><p>σ = [ ½ Σ<sub>m</sub> (<i>E</i><sub>m</sub>/<i>n</i> − <i>Ē</i>/<i>n</i>)<sup>2</sup> ]<sup>1/2</sup>.&nbsp;&nbsp;&nbsp;(3)</p></div>
The atomic force disagreement is the square root of the summed variances of the three force components of an atom.

**Cross-model disagreement.** With offsets *d*<sub>e</sub> fitted in the same way to the difference of the two models, so that no DFT label enters,
<div class="eq"><p><i>D</i> = | (<i>E</i><sub>CHGNet</sub> − <i>E</i><sub>MACE</sub>)/<i>n</i> − Σ<sub>e</sub> <i>x</i><sub>e</sub> <i>d</i><sub>e</sub> |.&nbsp;&nbsp;&nbsp;(4)</p></div>
Here an element with too few fitting structures receives *d*<sub>e</sub> = 0, and the structure is kept.

**Model strain.** *S* = 1 − *V*/*V*<sub>0</sub>, where *V*<sub>0</sub> is the volume at which the model pressure vanishes when the cell is scaled isotropically at fixed fractional coordinates.

**Ranking.** For a signal *q*, the reported correlation is the mean over the pressure bins *b* = 1, …, *K*,
<div class="eq"><p><i>B</i>(<i>q</i>) = (1/<i>K</i>) Σ<sub>b</sub> ρ<sub>Spearman</sub>(<i>q</i>, <i>e</i> | <i>b</i>),&nbsp;&nbsp;&nbsp;(5)</p></div>
with infinite values ranked highest and ties given their average rank.

**Recall.** For a budget *f* and a threshold *t*, with *T*<sub>f</sub> the fraction *f* of structures with the highest signal and ties broken at random,
<div class="eq"><p><i>R</i><sub>f</sub> = |{<i>s</i> ∈ <i>T</i><sub>f</sub> : <i>e</i> &gt; <i>t</i>}| / |{<i>s</i> : <i>e</i> &gt; <i>t</i>}|.&nbsp;&nbsp;&nbsp;(6)</p></div>

**Acceptance.** Calibration structures are sorted by score, and thresholds at 5% steps are tested from the strictest. If *k* of the *n*<sub>a</sub> calibration structures below a threshold have *e* > 0.5 eV/atom, the one-sided 90% Clopper–Pearson bound is
<div class="eq"><p><i>U</i> = Beta<sup>−1</sup>(0.90; <i>k</i> + 1, <i>n</i><sub>a</sub> − <i>k</i>).&nbsp;&nbsp;&nbsp;(7)</p></div>
Testing stops at the first threshold where *U* exceeds the limit (10% in E024, E025 and E027; 8% in E028). The last threshold that passed is used, and new structures with scores at or below it are accepted. The first step is 5% of the calibration sample in E024, E025 and E027, and 10% in E028.

## 3.7 Status of the analyses

**Table 3.** Status of each analysis.

| Analysis | Status |
|---|---|
| E014 external test of seven statements | Pre-registered, confirmatory |
| E019 warning rule on new systems | Pre-registered, prospective |
| E024, E025 PRESSURE-GUARD | Pre-registered, prospective |
| E027 cross-model disagreement | Pre-registered, prospective; frozen after the E024 and E025 samples were drawn and before any of their results was read. For sample 2 the MACE errors were already known |
| E028 corrected acceptance rule | Pre-registered, prospective; designed after the E025 failure, before any E027 result |
| E021 matched pairs; E026 change of training data | Pre-registered; data and earlier results partly known |
| E018 lanthanide test; E010 second reference; E013 further models | Pre-registered; informed by earlier results |
| E022 calibration under shift; E015 and E016 budgets and targets | Exploratory |
| Noble-gas diagnosis; E017 alignment | Post hoc |

# 4. Baseline evaluation

On Alexandria the energy error of MACE-MP-0 medium grows from 31 meV/atom at 0 GPa to 2,018 meV/atom at 150 GPa. Compression strain alone ranks these errors at 0.48, latent distance at 0.38 and ensemble spread at 0.52 (within-pressure Spearman; 21,840 compressed test structures).

- **The type of signal matters more than the model.** In the pre-registered comparison E013, strain beat latent distance in three of four tests (CHGNet and MACE small, each for lanthanide and non-lanthanide compounds), and ensemble spread beat strain in both classes.
- **Energy and force uncertainty are not interchangeable.** ORB-v3's confidence head ranks its force errors at 0.58 and its energy errors at −0.01. At DFT-relaxed geometries the DFT forces are nearly zero, so the force error is almost the model's own predicted force, which a user can read directly.
- **Lanthanide compounds are not an exception.** An earlier claim of this project, that latent distance is the better warning for them, failed a larger pre-registered test (E018; strain better by 0.10 [0.07, 0.14]) and is withdrawn.

# 5. External validation

## 5.1 Statements from one benchmark did not transfer

Seven statements taken from Alexandria were fixed in advance and tested on 5,000 OpenCSP structures from chemical systems absent from both MPtrj and Alexandria (E014).

**Table 4.** Pre-registered external test. Differences in mean within-bin Spearman correlation unless stated; intervals adjusted for seven decisions.

| ID | Statement | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| V1 | Latent distance is weak (< 0.30) for non-lanthanide compounds | correlation 0.38 [0.33, 0.43] | **contradicted** |
| V2 | Strain beats latent distance, non-lanthanide | −0.44 [−0.52, −0.35] | **contradicted** |
| V3 | Latent distance beats strain, lanthanide | strain − latent −0.40 [−0.48, −0.32] | supported |
| V4 | Latent distance adds meaningfully beyond strain | +0.33 [0.28, 0.38] | supported |
| V5 | Strain beats latent distance for force errors | −0.22 [−0.27, −0.16] | **contradicted** |
| V6 | Latent distance catches more of the worst 1% than strain | recall −0.06 [−0.18, +0.02] | inconclusive |
| V7 | Ensemble spread beats latent distance | −0.15 [−0.20, −0.10] | **contradicted** |

Strain, the strongest simple signal on Alexandria, had no value on OpenCSP (−0.05). V6 was uninformative by design: a quarter of the structures share an infinite latent distance, and the frozen code gives ties their average rank, so none of them could enter the top decile.

## 5.2 Does uncertainty identify failure, or unfamiliar chemistry?

Mostly the second, for latent distance. He, Ne, Ar and Kr occur in fewer than 200 of 1.58 million MPtrj frames each and in none of the 5,000 reference frames. Structures containing them receive an infinite latent distance. They make up 25% of the external sample, and their median error is 0.56 eV/atom against 0.18 for the others.

- A yes/no flag for a missing element ranks errors at 0.39, slightly better than the full latent distance (0.36).
- Without these structures, latent distance falls to 0.14 [0.11, 0.18] and ensemble spread becomes the best signal at 0.31.
- The ensemble has the opposite weakness. Its members share their training data and can agree on a wrong answer for an element that none of them has seen.

This analysis was made after the result was known. It suggested a rule: **recompute structures that contain a missing element first, then rank the rest by ensemble spread.**

## 5.3 The rule held on new chemical systems

We froze the rule and five predictions and tested them on 5,000 further OpenCSP systems, half of them absent from MPtrj (group U) and half present (group K).

**Table 5.** Pre-registered prospective test of the warning rule (E019). Intervals adjusted for five decisions.

| ID | Statement | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| R1 | Rule beats latent distance, systems absent from training | +0.10 [0.06, 0.14] | supported |
| R2 | Rule beats latent distance, systems present in training | +0.06 [0.01, 0.11] | supported |
| R3 | Ensemble beats latent distance where no element is missing | +0.12 [0.07, 0.16] | supported |
| R4 | Structures needed to find 80% of the worst 5% (random: 0.80) | 0.40 [0.33, 0.53] | supported |
| R5 | Adding the missing elements to the reference lowers the latent correlation in U | +0.48 [0.41, 0.54] | supported |

R5 supports the diagnosis of Section 5.2 by intervention. When 1,934 MPtrj frames containing the rare elements were added to the reference, the correlation of latent distance in group U fell from 0.36 to −0.11, although the potential itself did not change.

**The rule has a clear weakness.** Its first picks are all structures with a missing element, and within that group no signal ranks errors (ensemble spread −0.04). With 10% of structures sent to DFT it finds 8% of the worst 1%, whereas ensemble spread alone finds 62%. The rule suits large budgets, and the ensemble suits small ones. This motivated the framework of Section 9.

# 6. Which change breaks which signal?

Alexandria and OpenCSP differ in chemistry, structure type, cell size and DFT settings at once. Table 6 changes fewer things at a time. This is a controlled comparison and not proof of cause.

**Table 6.** Within-bin correlation of each signal with the energy error of MACE-MP-0 medium.

| What changes | Comparison | Strain | Latent distance | Ensemble spread |
|---|---|---|---|---|
| Chemistry, within OpenCSP (E019, no missing element) | Systems present in MPtrj → absent | not computed | 0.27 → 0.13 | 0.33 → 0.32 |
| Elements missing from the reference, within OpenCSP | Covered → missing | not computed | 0.21 → undefined (all infinite) | 0.32 → −0.04 |
| Structure type and reference, same chemical systems (E021) | Alexandria → OpenCSP | 0.47 → 0.23 | 0.32 → 0.30 | 0.47 → 0.38 |
| the same, element offsets removed on both sides | Alexandria → OpenCSP | 0.28 → 0.23 | 0.21 → 0.30 | 0.34 → 0.38 |
| Structure type, training-like reference (E024) | OMat24 | −0.16 | 0.14 | 0.33 |

## 6.1 Matched chemical systems

We paired 1,439 Alexandria and OpenCSP structures with the same chemical system and pressure range (1,046 systems). Two statements were fixed in advance.

- **M1: strain ranks errors better on Alexandria than on OpenCSP.** Difference +0.24 [0.16, 0.31] (adjusted interval): **supported**.
- **M2: the same for latent distance.** Difference +0.02 [−0.06, 0.10]: **inconclusive**.

**The support for M1 depends on how energies are aligned.** The primary comparison uses raw Alexandria errors and offset-corrected OpenCSP errors. When per-element offsets are removed from Alexandria as well, the difference shrinks to +0.05 [−0.03, 0.14] and is no longer distinguishable from zero. For latent distance it becomes −0.09 [−0.17, −0.01], in favour of OpenCSP.

Two readings are possible. Part of strain's apparent skill on Alexandria may come from energy errors that depend on composition alone. But the Alexandria offsets were fitted at the same pressure, so they can also absorb real compression errors that strain should detect. The data do not separate the two. We therefore do not claim that structure type alone explains why strain failed.

## 6.2 What the comparisons show

- **Chemistry probably contributes to strain's failure.** On all external OpenCSP structures strain had no value (−0.05). On systems that also occur in Alexandria, none of which contains a missing element, it reaches 0.23 on OpenCSP. The two samples also differ in their pressure ranges, so this is an indication only.
- **Latent distance depends on chemical coverage.** Its correlation halves between systems present in and absent from MPtrj, even where every element is covered.
- **Ensemble spread is the most stable of the three.** Where no element is missing, it stays between 0.32 and 0.47 in every row of Table 6. It fails where an element is missing, because its members share the gap.
- **No signal is reliable everywhere.** The best one changes with the dataset, which is why a benchmark on one dataset cannot settle the question.

# 7. Calibration under shift

**Table 7.** Nominal 90% split-conformal intervals for the energy error of MACE-MP-0 medium (E022, exploratory). The worst subgroup is the lowest coverage over pressure and chemistry groups with at least 50 structures. Half-widths in eV/atom.

| Calibrated on → applied to | Interval | Coverage | Worst subgroup | Median half-width |
|---|---|---|---|---|
| Alexandria → Alexandria | One width | 0.90 | 0.55 | 0.98 |
| | By pressure and chemistry | 0.90 | 0.89 | 0.64 |
| | By pressure, scaled by latent distance | 0.90 | 0.86 | 0.39 |
| Alexandria → OpenCSP | One width | 0.74 | 0.60 | 0.41 |
| | By pressure and chemistry | **0.54** | 0.22 | 0.21 |
| | By chemistry, scaled by latent distance | 0.83 | 0.75 | 0.50 |
| OpenCSP → new OpenCSP systems | One width | 0.93 | 0.84 | 1.19 |
| | By missing element, scaled by ensemble spread | 0.91 | 0.86 | 0.68 |

![](../../figures/v11_calibration.png)
**Figure 1.** Coverage of nominal 90% intervals over all structures and in the worst subgroup, within a dataset and after transfer (E022, exploratory).

- **Average coverage hides failing groups.** One width reaches 90% on Alexandria overall and 55% in its worst group.
- **Finer calibration repairs this and transfers worse.** Conditioning on pressure and chemistry lowers coverage on OpenCSP from 74% to 54%.
- **No variant reached 90% on OpenCSP without labels from OpenCSP.**
- **A small local sample restores coverage.** With 200 labelled OpenCSP structures the mean coverage over 100 draws is 0.90, and 95% of draws exceed 0.87. With 50 labels, 95% of draws exceed 0.83.
- **Sequential adaptation works when labels keep arriving.** In a simulated switch from Alexandria to OpenCSP, a fixed interval stays at 0.74, while adaptive conformal inference [32] returns to 0.90. It needs a DFT label for every structure, so it monitors a workflow and does not save calculations.
- **Correct intervals are wide.** Half-widths near 0.7 eV/atom or more on OpenCSP are of no use for ranking stable phases.

The coverage guarantee of conformal prediction assumes exchangeability. The transfers from Alexandria to OpenCSP violate it, and we claim no guarantee for them.

**Earlier results, pre-registered after exploration.** Calibration at pressures absent from the calibration set (E004) reached its criterion for MACE-MP-0 medium (coverage 0.921) and missed it for ORB-v3. Intervals did not transfer between two PBE references for the same materials (coverage 38–84%).

# 8. Uncertainty benchmark and catastrophic failures

## 8.1 Comparison on data already used (exploratory)

**Table 8.** Signals for the energy error of MACE-MP-0 medium on OpenCSP (E023). Correlations are within-bin Spearman values for structures without a missing element (3,743 in sample 1; 4,328 in sample 2). Recall is the share of errors above 1 eV/atom found among the 10% of those structures with the highest signal.

| Signal | Sample 1: correlation | Recall | Sample 2: correlation | Recall |
|---|---|---|---|---|
| **Cross-model disagreement, MACE against CHGNet** | **0.53 [0.51, 0.56]** | **0.74** | **0.55 [0.53, 0.58]** | **0.86** |
| Ensemble spread, three MACE models | 0.31 [0.28, 0.34] | 0.29 | 0.32 [0.30, 0.36] | 0.41 |
| Pressure spread | 0.21 | 0.26 | 0.26 | 0.36 |
| Latent distance, mean over atoms | 0.17 | 0.24 | 0.25 | 0.29 |
| Latent distance, maximum | 0.14 | 0.24 | 0.21 | 0.27 |
| Mahalanobis distance, maximum | – | – | 0.23 | 0.26 |
| Force disagreement, largest atom | 0.13 | 0.22 | 0.20 | 0.34 |
| Force disagreement, mean over atoms | 0.14 | 0.22 | 0.20 | 0.35 |
| Model force size | 0.13 | 0.25 | 0.13 | 0.29 |
| Model pressure | 0.03 | 0.32 | 0.08 | 0.33 |

- **Disagreement between architectures is far ahead.** The value on sample 1 was found in exploration. CHGNet was run on sample 2 only after a prediction had been fixed (Section 9.4). Disagreement also leads on Alexandria (0.67 against 0.52 for the ensemble, all compressed test structures). Its correlation on sample 1 rises with pressure from 0.42 at 0–20 GPa to 0.62 at 80–100 GPa.
- **A likely reason is that the MACE models share errors.** The signed error of MACE medium correlates at 0.52 and 0.49 with those of MACE small and large, and at 0.38 with that of CHGNet.
- **Local atomic uncertainty did not help for energies.** The largest force disagreement on any atom was no better than the mean over atoms.
- **A statistically refined distance did not help much.** A per-element Mahalanobis distance was close to the five-neighbour distance.

## 8.2 Chemical stress test (exploratory)

**Table 9.** Samples 1 and 2 of OpenCSP together (10,000 structures; groups overlap). Signals as within-bin correlation.

| Group | Structures | Median error (eV/atom) | Severe errors | Latent distance | Ensemble spread |
|---|---|---|---|---|---|
| All | 10,000 | 0.21 | 10.9% | 0.35 | 0.23 |
| No missing element | 8,071 | 0.17 | 7.0% | 0.18 | 0.32 |
| Missing element | 1,929 | 0.55 | 27.5% | none (all infinite) | 0.02 |
| Noble gas | 2,388 | 0.61 | 31.7% | −0.23 | 0.10 |
| Lanthanide | 3,882 | 0.22 | 11.1% | 0.33 | 0.24 |
| Transition metal | 6,995 | 0.20 | 10.3% | 0.35 | 0.25 |
| Oxide or halide | 3,055 | 0.20 | 9.0% | 0.26 | 0.27 |

Structures with a missing element fail about four times as often as the others, and inside that group latent distance and ensemble spread say nothing about which ones fail. Almost all structures are ternary (9,653), so the data cannot answer how reliability changes from elemental to multicomponent systems.

## 8.3 A fixed budget: 100 of 1,000 structures (exploratory)

**Table 10.** Means over 200 random pools of 1,000 structures from sample 2, each with about 90 severe errors.

| Selected by | Severe errors found | Large errors left (> 0.5 eV/atom) | Mean error left (eV/atom) |
|---|---|---|---|
| Random | 8.9 | 21.2% | 0.38 |
| Model pressure | 18.2 | 18.9% | 0.34 |
| Force disagreement, largest atom | 20.7 | 18.6% | 0.33 |
| Ensemble spread | 24.8 | 18.3% | 0.32 |
| Latent distance | 27.2 | 17.7% | 0.34 |
| Missing element, then ensemble spread | 27.2 | 17.5% | 0.34 |

Every signal beats random choice by a factor of two to three. None makes the remaining 900 predictions safe: more than one in six is still wrong by over 0.5 eV/atom.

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

The Alexandria benchmark, WBM-MatPES, OpenCSP, MPtrj and OMat24 are public. Code, protocols, sample manifests, frozen guard files with their hashes, result files and per-structure errors and signals are at https://github.com/Anushrutghi/pressure-blind-uq, for this version (E013–E028) and for version 9. The script `research/ext/verify_v11.py` recomputes the main estimates from these files without running a model. The raw model outputs (about 610 MB) and the original repository history, which holds the protocol tags, **have not yet been deposited**. Every frozen analysis was run once. Its main estimates were recomputed by scripts that import no project code (Supplementary Information). E026, E027 and E028 were rerun from a fresh copy of the repository with the stored model outputs and gave identical result files. This was done on the same computer and with the same software environment. A complete rerun on another machine, including the model calculations, has not been done.

# 14. Conclusion

Warnings about the reliability of universal interatomic potentials under compression held only under the conditions in which they were tested. Strain, latent distance, calibrated intervals and a first decision rule each worked on one source of structures and failed or lost value on another. Disagreement between two architectures was the exception among the signals studied: in predictions fixed in advance it found more severe errors than a same-architecture ensemble on both external datasets. Combined with other signals and 1,000 local labels, it supported a rule that accepted 61% of new structures with 4.8% large errors, for one generator of structures. Whether the rule holds for other generators, other pairs of models and the much smaller errors that decide phase stability remains open.

# Supplementary Information

A separate file contains full results and protocols of all experiments, including negative ones, and the supplements of earlier versions.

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
31. M. Kellner, T. Hansen, T. Bligaard, K. W. Jacobsen, M. Ceriotti. Errors that matter: Uncertainty-aware universal machine-learning potentials calibrated on experiments. arXiv:2604.24607 (2026).
32. I. Gibbs, E. Candès. Adaptive conformal inference under distribution shift. arXiv:2106.00170 (2021).
33. N. M. Chtchelkatchev, M. V. Magnitskaya, R. E. Ryltsev. Adaptive fine-tuning of foundation models for crystal structure prediction: Discovery of high-pressure phases in the CaFeNi system. arXiv:2606.30870 (2026).

