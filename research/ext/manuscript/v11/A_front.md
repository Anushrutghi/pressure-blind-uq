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
