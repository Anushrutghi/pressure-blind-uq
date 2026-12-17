---
title: "What Do the Uncertainty Estimates of Two Universal Interatomic Potentials Capture Under Compression? Composition, Strain and Catastrophic Failures"
authors: "Anushrut Ghimire"
affiliation: "Independent researcher"
date: "December 2026 · Preprint · Code and data: <a href='https://github.com/Anushrutghi/pressure-blind-uq'>github.com/Anushrutghi/pressure-blind-uq</a>"
keywords: "universal machine-learned interatomic potentials · uncertainty quantification · high-pressure materials science · distribution shift · conformal prediction · DFT reference dependence"
---

::: abstract
**Background.** Users of universal machine-learned interatomic potentials (uMLIPs) rely on uncertainty estimates to flag unreliable predictions. Under compression, errors grow with compression and depend on composition, so uncertainty can rank errors well while adding little to what a user already knows. **Methods.** We evaluated MACE-MP-0 and ORB-v3 on 64,085 Alexandria PBE structures (0–150 GPa), comparing native uncertainty with compression strain and a labelled chemistry lookup, and re-tested conclusions on 38,219 structures of a second DFT reference and with strain from the model's own relaxations. **Findings.** MACE-MP-0's latent-distance ranking of energy errors did not decline from 25 to 150 GPa in either chemistry class, but for non-lanthanide compounds it was weak throughout (Spearman ≤ 0.30); a pre-registered rise for them under the second reference was explained, post hoc, by per-element offsets between references. Uncertainty largely encoded composition. Given strain from DFT volumes, it added +0.02 to +0.07 Spearman (exploratory; linear and post hoc nonlinear models), while strain added +0.07 to +0.30. In a pre-registered exploratory test with strain from the model's own relaxations, strain still ranked errors better for non-lanthanide compounds (+0.23 [+0.06, +0.39]), but uncertainty was better for lanthanide compounds (+0.17 [+0.04, +0.31]; not robust to excluding collapsed relaxations). Uncertainty's top decile contained 96% [92%, 99%] of errors above 10 eV/atom (post hoc). ORB-v3's confidence head did not rank energy errors on its own. Calibration required per-pressure fitting and did not transfer across references. **Significance.** uMLIP uncertainty under compression should be benchmarked against label-free physical signals, chemistry by chemistry, with reference offsets aligned, and calibrated at the pressure and reference of use.
:::

# 1. Introduction

## 1.1 Machine-learned interatomic potentials

Machine-learned interatomic potentials fit the potential-energy surface computed by density-functional theory (DFT) and evaluate it at a small fraction of the cost. Universal potentials (uMLIPs) trained on databases spanning most of the periodic table, such as MACE-MP-0 [12], ORB-v3 [10] and MatterSim [9], are now used for relaxation, screening and molecular dynamics without system-specific training. Their accuracy depends on how well the training data cover the configurations met in use, and users rarely know where that coverage ends.

## 1.2 The challenge of extreme compression

High pressure shortens interatomic contacts below those found in near-ambient databases and changes bonding and stable phases. For a uMLIP, compression is a distribution shift, and accuracy degrades with it. In a benchmark of uMLIPs from 0 to 150 GPa, energy and volume errors grew with pressure [1]. Enthalpy errors of hundreds of meV/atom to several eV/atom were reported at 150 GPa, with opposite signs across models [2], and force errors are larger under compression than under extension [3]. Phase stability is decided by enthalpy differences of a few to tens of meV/atom, so errors of this size can reverse conclusions.

## 1.3 Uncertainty quantification and what it should add

Uncertainty quantification (UQ) aims to flag predictions that should not be trusted. Common approaches are:
- latent-space distance to the training data [17];
- ensemble variance [4];
- dedicated confidence heads [10];
- disagreement between independently trained models [18].

Calibration then maps scores to intervals with a stated coverage, and split-conformal prediction gives finite-sample coverage under exchangeability [14, 16].

Under compression, a score can rank errors well for an uninteresting reason. Errors grow with compression and depend on composition, so any quantity that tracks compression or composition will rank them. For uncertainty to be worth computing, it must therefore beat chance and also add information beyond signals a user already has: how compressed a structure is, which elements it contains, and the pressure itself.

## 1.4 Research gap

Existing work shows the following:
- uMLIP accuracy degrades with pressure [1–3];
- UQ and conformal calibration can work for MLIPs under other shifts [7, 17, 18].

It does not establish:
- (i) whether uMLIP uncertainty keeps ranking errors *within* each pressure as pressure rises;
- (ii) what information that ranking reflects;
- (iii) whether it adds anything beyond label-free physical signals and simple chemistry baselines;
- (iv) whether the conclusions survive a change of DFT reference;
- (v) whether calibration transfers across pressures and references.

## 1.5 Research questions

For the two uMLIPs that provide native uncertainty, MACE-MP-0 and ORB-v3, we ask:

- **RQ1.** Does model uncertainty keep its ability to rank energy errors as pressure rises?
- **RQ2.** What does that ranking reflect: composition, compression, or structure-specific information?
- **RQ3.** Does uncertainty add value beyond label-free physical signals and labelled chemistry baselines?
- **RQ4.** Are these conclusions robust to the choice of DFT reference?
- **RQ5.** Can calibrated intervals follow compression, to unseen pressures and across references?

Three exploratory analyses support the interpretation:
- pressure tracking in pooled detection metrics;
- cross-model deviation;
- shared error across architectures.

Section 3.9 states the evidential status of every analysis.

## 1.6 Contributions

We propose no new uncertainty or calibration method. Our contributions are evaluative:

1. A pressure-resolved evaluation, on 64,085 DFT structures, showing that MACE-MP-0's latent-distance uncertainty does not lose its ranking ability between 25 and 150 GPa in either chemistry class, under two DFT references, including a pre-registered replication; but for non-lanthanide compounds its ranking is weak at every compressed pressure. ORB-v3's confidence head does not rank energy errors on its own (RQ1, RQ4).
2. A direct test of incremental value. Once compression strain is known, MACE-MP-0's uncertainty adds little to error ranking, while strain adds substantially to uncertainty; with strain from the model's own relaxations this holds for non-lanthanide compounds, while uncertainty is the better warning for lanthanide compounds (RQ2, RQ3).
3. Evidence that the two DFT references differ, for the typical structure, mainly by per-element offsets. Raw, these offsets change uncertainty trends (a spurious non-lanthanide rise) and comparisons with a reference-specific baseline. After robust alignment the references agree for the typical structure, and the lanthanide rise in uncertainty ranking persists under every outlier-resistant fit we tried, though not under least squares (RQ4).
4. Evidence that calibration must follow both pressure and reference. Per-pressure calibration restores coverage. Transfer to unseen pressures succeeded for one model under a pre-registered test. Intervals calibrated on one reference under-cover on another (RQ5).
5. Two methodological lessons for UQ evaluation under any shift:
   - a within-group permutation control can be empty when most groups are singletons;
   - "disagreement" with a more accurate model measures that model's accuracy, not uncertainty.

# 2. Related Work

## 2.1 Universal interatomic potentials

- **MACE-MP-0** is an equivariant message-passing potential trained on MPtrj [12, 13], the Materials Project relaxation trajectories, which contain few compressed structures.
- **ORB-v3** is trained on OMat24 [10, 11], configurations generated from Alexandria structures. It has a per-atom force-error confidence head.
- **MatterSim** was trained on MPtrj, Alexandria and proprietary molecular dynamics up to 1000 GPa [9].

Near equilibrium these potentials are systematically too soft, because their training data over-sample near-equilibrium configurations [22]. Benchmarks under pressure [1–3] evaluate accuracy, not uncertainty.

## 2.2 Uncertainty estimation in atomistic machine learning

- **Latent distance.** Latent-space distances were combined with conformal prediction for MLIPs [17], including under non-i.i.d. splits. GRACE foundation potentials include a per-element extrapolation grade [6].
- **Ensembles and confidence heads.**
  - Ensemble-based UQ methods were compared, including under strain [4].
  - Evidential and last-layer methods were compared on equation-of-state curves [5].
  - Misspecification-aware ensembles give uncertainty on relative orderings [8].
  - Pre-trained UQ models were evaluated on out-of-domain adsorption energies [19].
- **Earlier evaluations.** Neural-network potential ensembles are often overconfident out of distribution and need per-system calibration [25]; single-model methods do not consistently outperform ensembles [26]; extrapolation grades based on D-optimality guide active learning [27].
- **Model disagreement.** A heterogeneous ensemble of pretrained uMLIPs was proposed as a universal uncertainty metric [18].

From the full texts, none of these works compares uncertainty with label-free physical descriptors of the shift itself or with composition lookups, and none studies pressure; strain is studied only for one system-specific potential [4] and in tension [18]. Transfer across DFT references has been studied for calibration [7], not for the ranking ability of uncertainty under compression.

## 2.3 Calibration and conformal prediction

- **Split-conformal prediction** gives distribution-free coverage under exchangeability [14, 16]. With grouped data, exchangeability holds between groups [15].
- **Feature-conditioned quantiles** cover composition and functional shifts [7].
- **Conformal risk control** has been used to decide when to fall back to DFT [21].
- **Evaluation criteria.** UQ for materials properties is judged by calibration, sharpness and dispersion [23]. Calibration conditional on the predicted uncertainty (consistency) differs from calibration conditional on input features (adaptivity) [24]; per-pressure coverage is an adaptivity check with pressure as the feature.
- **Covariate shift:** coverage can be restored by likelihood-ratio weighting when the ratio is known or estimable [20].

## 2.4 Pressure as a shift variable

Pressure is an unusual shift because it is a known, continuous control variable. Calibration can be stratified by it. Scores can also track it, or the compression it causes, rather than the model's errors. When the failure rate rises with pressure, pooled metrics reward any score that recognises pressure. When errors grow with compression, within-pressure metrics reward any score that recognises compression. Both effects call for baselines that know only pressure, compression or composition.

## 2.5 Positioning

**Table 1.** Positioning of this study. Prior work characterised from the full texts (arXiv HTML versions).

| Study | Uncertainty method | Shift studied | Within-condition ranking | Non-UQ baselines | More than one DFT reference | Calibration under the shift |
|---|---|---|---|---|---|---|
| [4] | Ensembles (bootstrap, dropout, initialisation, snapshot) | ±10–20% lattice strain, carbon allotropes, system-specific potential | per structure type, in-distribution only | – | – | qualitative |
| [17] | Conformal + latent distance | held-out element (QM9 without fluorine) | – (pooled) | – | – | yes: 26% coverage for nominal 90% out of distribution |
| [7] | Last-layer UQ + flexible conformal calibration | dopants, MD trajectory, PBE → PBEsol / ωB97M-V | per element | random selection | yes (functional transfer) | yes |
| [18] | Heterogeneous ensemble of uMLIPs | datasets, dimers, composition, tensile strain | per dataset category | ORB-v3 confidence | yes (external sets) | accuracy–retention curves, no intervals |
| This work | Latent distance, head variance, confidence head, compression novelty | 0–150 GPa, 9,155 materials | yes | strain, chemistry lookup, cross-model deviation | yes (WBM-MatPES) | yes, incl. unseen pressures and across references |

# 3. Materials and Methods

## 3.1 Data and DFT references

**Primary reference.** We used the Alexandria PBE high-pressure benchmark distributed with [1] (CC-BY-4.0).
- **Size:** 9,155 materials, each relaxed with DFT at 0, 25, 50, 75, 100, 125 and 150 GPa, giving 64,085 structures with energy, force and stress labels.
- **Coverage:** 85 elements, 7,982 chemical systems, 1–6 atoms per cell.
- **Energies:** files store enthalpy; energy was recovered as *E* = *H* − *PV*.
- **Lanthanides:** 55.2% of structures (54.7% of the test split) contain a lanthanide (La–Lu).

Statistics are in Supplementary S1.

**Second reference.** The WBM-MatPES high-pressure sets [2] recompute the same Alexandria materials at 25–150 GPa.
- **Settings:** MatPES PBE (680 eV cutoff, no Hubbard *U*, no energy corrections, PAW setups newer than those of Alexandria), with independent DFT re-relaxation.
- **Labels:** enthalpies.
- **Use:**
  - for the test chemical systems (18,980 structures; exploratory analysis E005);
  - for the calibration chemical systems (19,239 structures; the pre-registered replication E010, Section 3.9).
- **No 0 GPa data:** the sets contain no 0 GPa structures.

## 3.2 Models

**Table 2.** Models and the signals each provides.

| Model | Training data | Native uncertainty | Role |
|---|---|---|---|
| MACE-MP-0 medium [12] | MPtrj [13] | latent distance *u*<sub>lat</sub>; probe-head variance *V*<sub>seed</sub> | scored model |
| ORB-v3 conservative-inf-omat [10] | OMat24 [11] (generated from Alexandria) | per-atom confidence head *u*<sub>conf</sub> | scored model |
| MatterSim v1 5M [9] | MPtrj, Alexandria, proprietary MD to 1000 GPa | none | accuracy reference; judge in exploratory deviation analysis |

Versions, checkpoints and hashes are listed in Supplementary S2.

## 3.3 Quality control

- **Stress convention.** VASP stresses were converted to the tension-positive convention. A unit test confirms that the recovered pressure matches its target.
- **Coverage.** All 64,085 structures were evaluated by all three models, and all 38,219 WBM-MatPES structures by MACE-MP-0, with no failed predictions.
- **Evaluation geometry.** All scores and errors are single-point evaluations at the DFT-relaxed geometry. This is the standard benchmark setting, but it differs from a workflow in which the model relaxes the structure itself (Section 5.6).

## 3.4 Splits and leakage prevention

- **Splits.** Materials were grouped by chemical system and split 40/20/40 into calibration, validation and test sets: 25,809, 12,796 and 25,480 structures, or 3,687, 1,828 and 3,640 per pressure. No chemical system appears in more than one split.
- **What "calibration" means here.** The uMLIPs were not trained on these splits. "Calibration" means fitting post-hoc maps and baselines.
- **Locked test split.** The test split was locked in code until the baselines were frozen.
- **Overlap.** Training-data overlap is assessed in Supplementary S9.

## 3.5 Uncertainty scores

Scores are oriented so that higher means less confident. Definitions are in Supplementary S4.

- **Latent distance, *u*<sub>lat</sub>.** For each atom, the mean Euclidean distance to its *k* = 5 nearest same-element neighbours among MACE descriptors of 5,000 MPtrj frames; *u*<sub>lat</sub> is the maximum over atoms. An element with fewer than *k* reference atoms gives +∞ (1.5% of structures), and such structures are ranked as most uncertain.
- **Probe-head variance, *V*<sub>seed</sub>.** The variance across five small MLPs fitted, with different seeds, to MPtrj energies from mean-pooled MACE descriptors. These are probe heads on a frozen backbone, not an ensemble of MACE models.
- **ORB-v3 confidence, *u*<sub>conf</sub>.** The expected bin of the per-atom force-error confidence head (50 bins over 0–0.3 eV/Å), averaged or maximised over atoms.
- **Compression novelty, δ<sub>max</sub>.** The maximum over atom pairs of max(0, 1 − *d*<sub>ij</sub>/*q*<sub>ab</sub>), where *q*<sub>ab</sub> is the 1st-percentile training distance of the element pair.
- **Detector *C*.** A logistic regression of failure on *z*(log *u*), *z*(δ<sub>max</sub>) and their product, fitted on calibration (protocol v6).

## 3.6 Baselines

A score is useful only if it beats signals that are cheaper or already available.

- **Compression strain, *S* = 1 − *V*(*P*)/*V*(0)** of the same material. *S* uses no energy labels; in the main analyses it uses DFT volumes, which are reference outputs (Section 4.4.1 replaces them with the model's own).
  - In practice it would come from the model's own relaxations.
  - It is undefined at 0 GPa.
- **Model pressure mismatch, |*P*<sub>model</sub> − *P*<sub>target</sub>|,** the model's stress at the DFT geometry against the target pressure.
  - It needs the DFT-relaxed geometry, so it is available in a benchmark but not after a model relaxation, where it is zero by construction.
  - It is reported, but not used for practical conclusions.
- **Chemistry × pressure lookup.**
  - Definition: for each element and pressure, the mean |ΔE| of calibration structures containing that element; a structure's score is the mean over its elements.
  - It is *supervised*: it uses DFT labels at the pressure of use on other chemical systems. It measures what such labels buy, not a label-free alternative.
- **Trivial controls.** Number of atoms; density.
- **Calibration comparators.**
  - nearest-pressure calibration;
  - a pressure-linear error scale;
  - constant-width intervals.

## 3.7 Statistical evaluation

- **Ranking.** *B*(*P*) is the within-pressure Spearman correlation between a score and |ΔE|.
- **Blindness rule (RQ1 gate).** A score is called blind if the Spearman trend of *B* over the seven pressures is negative *and* the upper 95% bound of *B*(150) − *B*(0) is below zero. WBM-MatPES analyses use 25 GPa as the baseline.
- **Topology-preserving (TP) subset.** Structures whose 0 GPa and compressed geometries match under pymatgen's structure matcher and have equal coordination numbers (pre-registered filter E1); 'All' denotes every structure. Failure discrimination (|ΔE| > 25 meV/atom, "F-abs") is measured by within-pressure AUROC.
- **Incremental value.** Within each pressure, features are rank-transformed with the calibration distribution. Then:
  - Linear models on the rank of |ΔE| and logistic models for F-abs are fitted on the calibration split and evaluated on the test split.
  - The value of uncertainty beyond a feature set is the gain in mean within-pressure Spearman (or AUROC) when uncertainty is added.
  - A gain is called meaningful only if it is ≥ 0.05 in Spearman or ≥ 0.02 in AUROC, with its 95% interval above zero (threshold fixed before the analysis).
- **Intervals.** Empirical coverage of 90% intervals, and the interval score IS = *w* + (1/α)·max(0, |ΔE| − *w*) with α = 0.1. Means and medians are reported, because catastrophic errors (up to 186 eV/atom at 150 GPa) dominate the mean.
- **Uncertainty of estimates.** 95% intervals by grouped bootstrap over chemical systems (200–2,000 resamples). Paired comparisons use the same resamples. Intervals for fitted models are conditional on the fitted maps.
- **Effect sizes.** Results are reported as effect sizes with intervals. Differences in rank correlation below about 0.05 are described as small.

## 3.8 Calibration

- **Per-pressure and pooled calibration.** *C* and an isotonic error scale are fitted on calibration. The conformal quantile is taken on validation, pooled or per pressure. Coverage is evaluated on test.
  - **Per pressure:** coverage is then guaranteed by construction under within-pressure exchangeability of chemical systems, so its result is a check, not a finding.
  - **History:** the procedure was redesigned after an earlier version, which reused the calibration split for the quantile, had been evaluated on test (Supplementary S8).
- **Transfer to unseen pressures (E004).**
  - Setup: scales fitted at ≤ 100 GPa and evaluated at 125–150 GPa, with candidate scales chosen on a development run by a fixed rule.
  - Pre-registration: committed before its single test evaluation, but after exploratory cross-model results on the test split had been computed (Section 3.9).
  - Guarantees: no coverage guarantee exists at unseen pressures.
- **Transfer across references (E005).** Intervals calibrated on Alexandria are evaluated on WBM-MatPES labels.

## 3.9 Evidential status of each analysis

**Table 3.** Analysis categories.

| Category | Meaning | Analyses |
|---|---|---|
| **Confirmatory (protocol v6)** | Committed before evaluation (tag `protocol-v6`) | Detection gain ΔAUROC of *C* (RQ3); shared error R1 (Section 4.7) |
| **Pre-registered gate (post-freeze amendment)** | Criterion committed after the v6 tag, on the calibration split. Prospective for MACE-MP-0 (its uncertainty run came later). For ORB-v3, predictions existed six minutes before the criterion was written; whether they were inspected first is unknown | Blindness gate (RQ1) |
| **Secondary** | Pre-listed in v6 | Within-pressure AUROC; robustness grid; per-pressure coverage (procedure later redesigned, see 3.8) |
| **Pre-registered, post-exploration** | Protocol committed before a single test evaluation, after related exploratory test results existed | Calibration transfer E004 (RQ5) |
| **Pre-registered exploratory test (E011)** | Protocol tagged before any relaxation (`protocol-E011`), after DFT-strain results were seen; reused test split | Strain from the model's own relaxations (RQ3) |
| **Post hoc (after the second review)** | Developed after the (AI-performed) reviews; disclosed in Appendix A | Nonlinear sensitivity, tail robustness, reference offset alignment (RQ3, RQ4) |
| **Pre-registered replication (hypothesis-informed)** | Protocol committed before any outcome existed (tag `protocol-E007`; registry E010). New reference labels on materials whose first-reference outcomes had been seen | Reference replication (RQ1, RQ3, RQ4) |
| **Exploratory** | Developed after inspecting results | Chemistry lookup, incremental value, composition analysis (RQ2, RQ3); second-reference analysis E005; pressure-only permutation; cross-model deviation; error decomposition |

- **Deviations from protocol v6.** The confirmatory analyses R4 and S1, and the rule that generalisation requires four of five models, were not carried out because only two models with native uncertainty were evaluated. These are protocol deviations.
- **Reuse of the test split.** The test split has been reused for exploratory analyses, all recorded in an experiment registry. Exploratory results are not corrected for multiplicity.

# 4. Results

## 4.1 Accuracy under compression

All three models degrade with pressure (Table 4, Fig. 1), reproducing [1].

- **Opposite signs at 150 GPa.** The systematic errors point in opposite directions: MACE-MP-0 is too stiff (median ΔE +426 meV/atom, calibration split) and ORB-v3 too soft (−157 meV/atom). Near equilibrium, by contrast, universal potentials are known to be systematically too soft [22]. MatterSim, trained up to 1000 GPa, stays closest to the reference.
- **ORB-v3's offset at 0 GPa.** Its median absolute error at 0 GPa falls to 5.5 meV/atom after a per-element correction (calibration split), from a median signed error of +66 meV/atom (test split), consistent with a difference in DFT settings between its training data and the reference.
- **Errors are concentrated by chemistry.** At 150 GPa, MACE-MP-0's mean absolute error is 0.96 eV/atom for non-lanthanide and 2.89 eV/atom for lanthanide test structures.
- **Heavy tail.** 185 test structures between 25 and 150 GPa have errors above 10 eV/atom (maximum 186 eV/atom). They are concentrated in Y and lanthanide compounds.
- **Failures become the majority.** F-abs failures rise from 34% to 96% of MACE-MP-0 structures between 0 and 150 GPa, and range from 64% to 93% for ORB-v3.

**Table 4.** Energy mean absolute error (meV/atom) on the test split; 3,640 structures per pressure; no failed predictions.

| Model | 0 GPa | 25 | 50 | 75 | 100 | 125 | 150 |
|---|---|---|---|---|---|---|---|
| MACE-MP-0 | 31 | 50 | 98 | 219 | 480 | 1,053 | 2,018 |
| ORB-v3 | 78 | 55 | 59 | 85 | 117 | 148 | 182 |
| MatterSim v1 | 12 | 25 | 37 | 48 | 58 | 66 | 75 |

![](figures/fig2_accuracy.png)
**Figure 1.** Energy error versus pressure (calibration split, 3,687 structures per pressure). (a) Mean absolute error, log scale. (b) Median signed error: MACE-MP-0 becomes too stiff and ORB-v3 too soft.

## 4.2 RQ1: Does uncertainty keep its ranking ability as pressure rises?

**Pre-registered gate (all structures, calibration split).** No score lost its ranking ability between 0 and 150 GPa (Table 5, Fig. 2).

- **MACE-MP-0, *u*<sub>lat</sub>.** It ranks errors moderately at 0 GPa (*B* = 0.39), dips at 25 GPa and rises to 0.45 at 150 GPa.
- **MACE-MP-0, *V*<sub>seed</sub>.** It has no skill at 0 GPa (−0.02) and reaches 0.47 at 150 GPa.
- **Test split.** The pattern replicated: *u*<sub>lat</sub> went from 0.38 to 0.49, a difference of +0.107 [+0.065, +0.148].
- **ORB-v3.** The confidence head ranks energy errors at chance at every pressure (|*B*| ≤ 0.09), although it ranks *force* errors well (*B* = 0.55–0.59).
  - Its formal pass of the gate on all structures is a drift from no skill to slightly negative skill.
  - Under the pre-declared offset-corrected label, the head also meets the blindness criterion: −0.30 [−0.35, −0.25] on all structures and −0.21 [−0.27, −0.14] on the topology-preserving subset.

**Table 5.** Blindness index *B*(*P*) on the calibration split, primary label (pre-registered gate); 95% grouped-bootstrap intervals. "All": all structures. "TP": the topology-preserving subset.

| Model | Score | Subset | 0 GPa | 50 | 100 | 150 | *B*(150) − *B*(0) | Blind |
|---|---|---|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | All | 0.39 | 0.29 | 0.42 | 0.45 | +0.06 [+0.02, +0.11] | no |
| MACE-MP-0 | *u*<sub>lat</sub> | TP | 0.39 | 0.30 | 0.47 | 0.55 | +0.16 [+0.10, +0.21] | no |
| MACE-MP-0 | *V*<sub>seed</sub> | All | −0.02 | 0.25 | 0.41 | 0.47 | +0.49 [+0.43, +0.55] | no |
| MACE-MP-0 | *V*<sub>seed</sub> | TP | −0.02 | 0.27 | 0.45 | 0.52 | +0.54 [+0.47, +0.61] | no |
| ORB-v3 | *u*<sub>conf</sub> | All | −0.01 | 0.02 | −0.04 | −0.09 | −0.08 [−0.13, −0.03] | formally |
| ORB-v3 | *u*<sub>conf</sub> | TP | −0.01 | 0.07 | 0.05 | 0.01 | +0.03 [−0.04, +0.09] | no |

![](figures/fig3_blindness__latent_kaggle.png)
**Figure 2.** Blindness index *B*(*P*) on (a) all structures and (b) the topology-preserving subset (calibration split). Solid lines: primary label. Dashed lines: offset-corrected label.

**The pooled result hides two chemistry classes (Table 6, Fig. 3).** Lanthanide compounds make up 55% of structures, and their pattern dominates the pooled curve. Separating them (exploratory; E009):

- **Non-lanthanide, from 0 GPa.** *u*<sub>lat</sub> ranks errors less well at every compressed pressure than at 0 GPa: 0.38 at 0 GPa, 0.23–0.30 from 25 to 150 GPa.
  - Without lanthanides, it meets the blindness rule: *B*(150) − *B*(0) = −0.18 [−0.25, −0.10] on calibration and −0.08 [−0.15, −0.005] on test.
- **Non-lanthanide, from 25 to 150 GPa.** No significant change on Alexandria: *B*(150) − *B*(25) = +0.025 [−0.045, +0.092] on test and −0.052 [−0.126, +0.016] on calibration.
- **Lanthanide.** Ranking falls from 0.35 to 0.15 between 0 and 25 GPa, then rises to 0.56.

**Pre-registered replication against a second reference (E010).** The replication tested the stratified question on 19,239 WBM-MatPES structures, with a 25 GPa baseline because WBM-MatPES has no 0 GPa data.
- **Non-lanthanide:** the rise from 25 to 150 GPa was established as pre-registered, *B*(150) − *B*(25) = +0.25 [+0.18, +0.33]. A post hoc analysis indicates it is an artefact of per-element offsets between the references at 25 GPa: on the same materials, Alexandria labels give 0.26 at 25 GPa and 0.23 at 150 GPa, and after robust offset alignment the WBM-MatPES difference becomes −0.05 [−0.12, +0.02] (Section 4.5).
- **Lanthanide:** the rise was also established, +0.31 [+0.26, +0.36]. It persists after alignment (+0.25 [+0.20, +0.31]) and on Alexandria labels for the same materials (+0.33 [+0.27, +0.39]).
- **Difference between classes:** inconclusive, +0.06 [−0.03, +0.15].

**Answer to RQ1.**
- Between 25 and 150 GPa, MACE-MP-0's uncertainty does not lose ranking ability in either chemistry class or under either reference. For non-lanthanide compounds it is flat once reference offsets are accounted for; for lanthanide compounds it rises under both references, and this survives robust offset alignment (+0.25 [+0.20, +0.31]) but not least-squares alignment (post hoc).
- For non-lanthanide compounds, ranking drops between 0 and 25 GPa and stays weak: at most 0.30 on Alexandria and 0.26 (E005) or 0.18 (E010) on WBM-MatPES. A user should not rely on it for these compounds.
- The headline rise in pooled results comes from lanthanide compounds.
- ORB-v3's confidence head has nothing to lose.

**Table 6.** Within-pressure Spearman correlation of MACE-MP-0's *u*<sub>lat</sub> with |error|, by chemistry class and DFT reference (exploratory except the E010 differences).

| Reference | Class | Structures | 0 GPa | 25 | 50 | 100 | 150 | Difference [95% CI] |
|---|---|---|---|---|---|---|---|---|
| Alexandria (test) | non-lanthanide | 11,543 | 0.38 | 0.27 | 0.24 | 0.24 | 0.30 | *B*(150) − *B*(0) = −0.08 [−0.15, −0.005]; *B*(150) − *B*(25) = +0.025 [−0.045, +0.092] |
| Alexandria (test) | lanthanide | 13,937 | 0.35 | 0.15 | 0.32 | 0.53 | 0.56 | — |
| WBM-MatPES, E005 (test chemsys) | non-lanthanide | 9,314 | — | −0.08 | 0.09 | 0.20 | 0.26 | — |
| WBM-MatPES, E010 (pre-registered) | non-lanthanide | 9,253 | — | −0.07 | 0.03 | 0.11 | 0.18 | *B*(150) − *B*(25) = +0.25 [+0.18, +0.33] |
| Alexandria, E010 materials (calibration) | non-lanthanide | 9,253 | — | 0.26 | 0.19 | 0.16 | 0.23 | — |
| Alexandria, E010 materials (calibration) | lanthanide | 9,986 | — | 0.20 | 0.30 | 0.49 | 0.52 | — |
| WBM-MatPES, E010 (pre-registered) | lanthanide | 9,986 | — | 0.31 | 0.42 | 0.59 | 0.62 | *B*(150) − *B*(25) = +0.31 [+0.26, +0.36] |

![](figures/fig14_references.png)
**Figure 3.** Within-pressure Spearman correlation of MACE-MP-0's latent distance with |error| under the Alexandria reference (test split) and the WBM-MatPES reference (E005, test chemical systems; E010, pre-registered, calibration chemical systems). (a) Non-lanthanide compounds. (b) Lanthanide compounds.

## 4.3 RQ2: What does the ranking reflect?

**Composition.** Which elements a structure contains explains about half of the within-pressure variance of *u*<sub>lat</sub>:
- R² = 0.49 at 25 GPa and 0.55 at 150 GPa (all structures, test).
- In lanthanide compounds at 150 GPa, adding strain raises R² from 0.52 to 0.70.

*u*<sub>lat</sub> is thus largely a descriptor of composition and, for lanthanides, of compression. These R² values are in-sample and partly built in, because *u*<sub>lat</sub> measures distances to per-element reference sets.

**Not merely element identity; residual information limited.** We decomposed each test error into a pressure-wide bias, a material offset (the material's mean error across pressures) and a pressure-specific residual.
- At 150 GPa, *u*<sub>lat</sub> correlates with |ΔE| at 0.49 and almost as strongly (0.48) with the error after removing per-element offsets, so it does not merely encode element identity.
- It correlates weakly with the size of the material offset (0.12 at 150 GPa).
- Its correlation with the pressure-specific residual varies between 0.04 and 0.27 across pressures (0.04 at 150 GPa), so the decomposition does not cleanly separate offset from residual information.
- Because errors at 0 GPa are small, its correlation with the change in error since 0 GPa (0.48 at 150 GPa) is essentially its correlation with the error itself.

**Partial correlations at 150 GPa (all structures).**
- Raw correlation: 0.49.
- Controlling for the chemistry lookup: 0.36.
- Controlling for strain and pressure mismatch: 0.11.

**Comparison with baselines (Fig. 4, Table 7).**
- **Labelled chemistry × pressure lookup.**
  - It matches *u*<sub>lat</sub> at 0 GPa and exceeds it at every higher pressure for MACE-MP-0. Its mean within-pressure Spearman exceeds that of *u*<sub>lat</sub> by 0.078 [0.056, 0.100].
  - Its own correlation also rises with pressure, so a rise in *B* is not specific to uncertainty.
- **Compression strain** (no energy labels; DFT volumes). From 50 GPa up it ranks MACE-MP-0's errors better than *u*<sub>lat</sub> in both chemistry classes: 0.39–0.61 against 0.23–0.30 for non-lanthanide compounds, and 0.38–0.62 against 0.32–0.56 for lanthanide compounds. At 25 GPa, where compression is small, it is slightly worse (0.18 vs 0.27 and 0.13 vs 0.15).
- **Trivial controls.** The number of atoms has little skill (|*B*| ≤ 0.11 for MACE-MP-0, ≤ 0.15 for ORB-v3). Density correlates negatively with MACE-MP-0's error within pressure, down to −0.51.

**Table 7.** Within-pressure Spearman correlation with |ΔE| on the test split (exploratory). Mean over the seven pressures, with 95% grouped-bootstrap interval.

| Model | Score | 0 GPa | 50 | 100 | 150 | Mean [95% CI] |
|---|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> (own) | 0.38 | 0.29 | 0.44 | 0.49 | 0.38 [0.36, 0.40] |
| MACE-MP-0 | *V*<sub>seed</sub> (own) | 0.03 | 0.25 | 0.40 | 0.46 | 0.29 [0.27, 0.31] |
| MACE-MP-0 | Detector *C* | 0.39 | 0.36 | 0.53 | 0.55 | 0.44 [0.42, 0.46] |
| MACE-MP-0 | Chemistry × pressure lookup (labelled) | 0.38 | 0.42 | 0.55 | 0.52 | 0.46 [0.44, 0.47] |
| ORB-v3 | *u*<sub>conf</sub> (own) | 0.01 | 0.02 | 0.03 | −0.06 | −0.01 [−0.03, 0.01] |
| ORB-v3 | Chemistry × pressure lookup (labelled) | 0.88 | 0.36 | 0.57 | 0.55 | 0.57 [0.56, 0.59] |

![](figures/fig15_information.png)
**Figure 4.** Within-pressure Spearman correlation with MACE-MP-0's |ΔE| (test split) for its latent distance, compression strain and the labelled chemistry × pressure lookup. (a) Non-lanthanide compounds. (b) Lanthanide compounds. Strain is undefined at 0 GPa.

**ORB-v3.**
- **The lookup** ranks errors well (mean 0.57), largely through ORB-v3's element-dependent offsets. Its high value at 0 GPa (0.88) reflects the offset of Section 4.1.
- **The confidence head** does not rank energy errors on its own (Table 7).

**Answer to RQ2.** MACE-MP-0's latent distance largely encodes composition and, for lanthanides, compression. It is not merely an element label, and it carries limited, pressure-dependent information about the pressure-specific residual (Spearman 0.04–0.27).

## 4.4 RQ3: Does uncertainty add value beyond available signals?

**Method.** We fitted models on the calibration split and evaluated them on test, within each chemistry class and over 25–150 GPa (Section 3.7).

**Main result (Table 8, Fig. 5).**
- **Strain alone ranks MACE-MP-0's errors better than *u*<sub>lat</sub> alone**: mean Spearman 0.48 against 0.38.
- **Uncertainty beyond strain:** +0.046 [+0.036, +0.055] for all structures, +0.050 [+0.036, +0.065] for non-lanthanide compounds and +0.024 [+0.014, +0.034] for lanthanide compounds.
- **Strain beyond uncertainty:** +0.146 [+0.129, +0.165] for all structures and +0.273 for non-lanthanide compounds.
- **Against the threshold fixed beforehand** (≥ 0.05 Spearman or ≥ 0.02 AUROC, with the interval above zero), only MACE-MP-0's non-lanthanide increment reaches it, and only exactly; ORB-v3's lanthanide increment (+0.071) exceeds it.
- **Sensitivity to model form (post hoc; Supplementary S14.2).** With gradient-boosted trees instead of linear models, uncertainty beyond strain is +0.069 [0.058, 0.079] (all), +0.045 [0.028, 0.060] (non-lanthanide) and +0.056 [0.043, 0.071] (lanthanide), and strain beyond uncertainty +0.17, +0.30 and +0.10. Which class clears the threshold therefore depends on the model; the robust statement is that uncertainty adds +0.02 to +0.07 in Spearman beyond strain (its failure-detection AUROC gains in the boosted models include zero), near the threshold, and strain adds +0.07 to +0.30 beyond uncertainty.

**Labelled lookup and ORB-v3.**
- Adding the labelled lookup to strain and *u*<sub>lat</sub> gains a further +0.03 to +0.05 for MACE-MP-0.
- For ORB-v3, the confidence head adds +0.007 (non-lanthanide) and +0.071 (lanthanide) beyond strain. It has no value on its own, and this conditional effect is unexplained.
- Labels add +0.23 to +0.31 beyond strain and head for ORB-v3, reflecting its per-element offsets.

**Table 8.** Incremental value, exploratory: gain in mean within-pressure Spearman correlation with 95% grouped-bootstrap interval (test split, 25–150 GPa; models fitted on calibration). Columns 3–6 give each model's own Spearman.

| Model | Class | *u* alone | strain alone | strain + *u* | + lookup | *u* beyond strain | strain beyond *u* | lookup beyond strain + *u* |
|---|---|---|---|---|---|---|---|---|
| MACE-MP-0 | all | 0.378 | 0.479 | 0.525 | 0.572 | +0.046 [0.036, 0.055] | +0.146 [0.129, 0.165] | +0.048 [0.040, 0.057] |
| MACE-MP-0 | non-lanthanide | 0.257 | 0.480 | 0.531 | 0.557 | +0.050 [0.036, 0.065] | +0.273 [0.236, 0.311] | +0.026 [0.017, 0.036] |
| MACE-MP-0 | lanthanide | 0.429 | 0.479 | 0.503 | 0.555 | +0.024 [0.014, 0.034] | +0.074 [0.058, 0.091] | +0.052 [0.041, 0.064] |
| ORB-v3 | all | 0.030 | 0.211 | 0.233 | 0.530 | +0.022 [0.013, 0.031] | +0.203 [0.179, 0.227] | +0.298 [0.276, 0.319] |
| ORB-v3 | non-lanthanide | 0.057 | 0.129 | 0.135 | 0.447 | +0.007 [0.001, 0.012] | +0.078 [0.036, 0.122] | +0.311 [0.277, 0.342] |
| ORB-v3 | lanthanide | 0.079 | 0.284 | 0.356 | 0.584 | +0.071 [0.055, 0.089] | +0.277 [0.238, 0.310] | +0.228 [0.202, 0.255] |

![](figures/fig16_increments.png)
**Figure 5.** Incremental value of uncertainty and strain (test split, 25–150 GPa; exploratory). (a) MACE-MP-0. (b) ORB-v3. Bars: gain in mean within-pressure Spearman correlation with 95% grouped-bootstrap interval. Dashed line: meaningful-gain threshold fixed before the analysis.

**Catastrophic failures: where uncertainty does add.** The top 10% of structures by *u*<sub>lat</sub>, taken within each pressure, contain:

| Errors | Events | *u*<sub>lat</sub> | Strain | Labelled lookup |
|---|---|---|---|---|
| > 10 eV/atom | 185 | 96% | 51% | 89% |
| > 1 eV/atom | 2,527 | 32% | 21% | 32% |

- **Not an artefact of infinite *u*.** None of the 185 catastrophic structures has *u*<sub>lat</sub> = +∞.
- **Robustness (post hoc; Supplementary S14.3).** The 185 events come from 116 materials in 85 chemical systems. Recall in the top decile is 0.96 [0.92, 0.99] (1,000 chemical-system resamples), against 0.51 [0.37, 0.69] for strain and 0.89 [0.81, 0.93] for the labelled lookup. It is not a rare-element effect: the rarity of a structure's least-represented element in the training reference catches 0.06 [0.01, 0.10], and compression novelty δ<sub>max</sub> 0.06 [0.02, 0.12]. The advantage holds for other cut-offs (errors above 5 eV/atom: 0.83 against 0.42 for strain in the top decile; top 5% for errors above 10 eV/atom: 0.77 against 0.11). Precision is low (8% of flagged structures are catastrophic), so it is a screen, not a classifier.
- **Caveat.** They are concentrated in five elements (Y and four lanthanides). The strain comparator here uses DFT volumes, not the model's own relaxations.
- **ORB-v3** has no error above 10 eV/atom.

**Model pressure mismatch** (the model's stress at the DFT geometry against the target pressure).
- Adding it to strain leaves almost nothing for *u*<sub>lat</sub> (+0.002 to +0.024).
- But at the DFT geometry this feature is essentially the model's stress error, and it is unavailable after a model relaxation. It is therefore not a practical label-free signal (Appendix A, D4.1).

**Detection gain from compression novelty (confirmatory).**
- Adding δ<sub>max</sub> to the frozen baseline improved pooled AUROC on the test split for both models (Table 9), meeting the pre-registered criterion. Because failures become more frequent with pressure, a pooled gain can come from recognising pressure alone.
- **MACE-MP-0:** *C* beats the baseline within every pressure, and a pressure-only permutation removes the gain, so it is structure-specific.
- **ORB-v3:**
  - Both scores are near chance within every pressure (AUROC 0.46–0.53), with *C* slightly above the baseline in six of seven bins; pooled within-bin difference +0.019 [+0.010, +0.027] (Fig. 6).
  - Shuffling δ<sub>max</sub> within pressure bins reproduces +0.0135 of the observed +0.0180.
  - The pre-registered within-group permutation (NC1) could not detect this, because 89% of its pressure × chemical-system groups contain a single structure.

**Table 9.** Detection gain from δ<sub>max</sub> and pressure-confound controls (test split).

| Model | Baseline AUROC | *C* AUROC | ΔAUROC [95% CI] (confirmatory) | Within-pressure *C* − baseline | NC1 *p* | Pressure-only permuted gain (*p*) | Robust settings |
|---|---|---|---|---|---|---|---|
| MACE-MP-0 | 0.824 | 0.836 | +0.011 [+0.008, +0.014] | +0.01 to +0.05 | 0.01 | −0.005 (0.001) | 108/108 |
| ORB-v3 | 0.576 | 0.594 | +0.018 [+0.012, +0.023] | both near chance; −0.02 to +0.04 | 0.87 | +0.0135 (0.019) | 72/108 |

![](figures/fig7_r2_test.png)
**Figure 6.** AUROC within each pressure bin for the frozen baseline and detector *C* on the test split (secondary). (a) MACE-MP-0. (b) ORB-v3. Dashed line: chance.

**Answer to RQ3.** On the Alexandria reference, with strain from DFT volumes, MACE-MP-0's uncertainty adds a small-to-modest amount to error ranking beyond strain (+0.02 to +0.07 Spearman, depending on chemistry class and model form), whereas strain adds more beyond uncertainty (+0.07 to +0.30). Its clearest distinct contribution is flagging catastrophic failures. ORB-v3's confidence head does not rank energy errors on its own; conditional on strain it adds +0.07 in lanthanide compounds, an effect we cannot explain. With strain from the model's own relaxations (Section 4.4.1), strain still beats uncertainty for non-lanthanide compounds, but uncertainty is better for lanthanide compounds.

### 4.4.1 Strain from the model's own relaxations (E011, pre-registered exploratory; reused test split)

Strain from DFT volumes is not available to a user, and errors at a fixed geometry grow almost mechanically with it. We therefore pre-registered an exploratory test (tag `protocol-E011`, committed before any relaxation, after the DFT-strain results had been seen) of strain computed from MACE-MP-0's own relaxations. The protocol disclosed one collapsed relaxation from a timing test on three calibration materials.
- **Sample.** 240 test materials (120 per chemistry class, one per chemical system, seeded).
- **Relaxation.** Each material was relaxed with MACE-MP-0 from its DFT 0 GPa structure, successively at 0, 50, 100 and 150 GPa (variable cell, FIRE, *f*<sub>max</sub> = 0.02 eV/Å, ≤ 300 steps). All 960 relaxations completed. All four pressures converged for 78% (non-lanthanide) and 91% (lanthanide) of materials; non-converged results are kept, as pre-specified.
- **Comparison.** Model strain *S*<sub>m</sub> = 1 − *V*<sub>m</sub>(*P*)/*V*<sub>m</sub>(0) against *u*<sub>lat</sub>, both ranking the same error at the DFT geometry, at 50, 100 and 150 GPa. Two decisions, Bonferroni-adjusted (α = 0.025 one-sided each), 2,000 material resamples.

**Table 8b.** E011 (full results in Supplementary S14.1): mean within-pressure Spearman difference *G* = *B*(*S*<sub>m</sub>) − *B*(*u*<sub>lat</sub>), with 95% interval.

| Class | Materials | *B*(*S*<sub>m</sub>) at 50 / 100 / 150 GPa | *B*(*u*<sub>lat</sub>) | *G* [95% CI] | Verdict | Loss from DFT to model strain | ρ(*S*<sub>m</sub>, *S*<sub>DFT</sub>) at 150 GPa |
|---|---|---|---|---|---|---|---|
| Non-lanthanide | 120 | 0.40 / 0.54 / 0.45 | 0.17 / 0.20 / 0.33 | **+0.23 [+0.06, +0.39]** | model strain better | 0.08 [0.04, 0.12] | 0.90 |
| Lanthanide | 120 | 0.42 / 0.32 / 0.24 | 0.43 / 0.53 / 0.55 | **−0.17 [−0.31, −0.04]** | *u*<sub>lat</sub> better | 0.25 [0.18, 0.32] | 0.77 |

**Reading.**
- **Non-lanthanide compounds.** Strain from the model's own relaxations keeps most of the value of DFT strain and ranks errors better than uncertainty. The practical recommendation (check compression before trusting uncertainty) holds for them.
- **Lanthanide compounds.** The model's own strain agrees less with DFT strain (ρ = 0.77 at 150 GPa) and loses most of its ranking value at high pressure (loss 0.25). Uncertainty is the better label-free warning here.
- **Collapses and convergence.** At 150 GPa, model relaxations reached less than 40% of the 0 GPa volume for 31 non-lanthanide and 14 lanthanide materials (minimum 4%; DFT minima 24% and 37%). Excluding these materials, or non-converged relaxations, leaves the non-lanthanide verdict unchanged (*G* = +0.31 [+0.09, +0.53] and +0.29 [+0.10, +0.47]); for lanthanide compounds the sign is unchanged but the interval then includes zero (*G* = −0.11 [−0.24, +0.02] in both cases), so the lanthanide verdict depends partly on materials whose model relaxation collapsed or did not converge.
- **Combination.** A rank average of model strain and *u*<sub>lat</sub>, with nothing fitted, did not consistently beat the better of the two (−0.13 to +0.06).
- **Scope.** MACE-MP-0 only; errors are still measured at the DFT geometry; 120 materials per class give wide intervals.

## 4.5 RQ4: Are the conclusions robust to the DFT reference?

The WBM-MatPES reference recomputes the same materials with different DFT settings (Section 3.1). Comparing MACE-MP-0's signed errors against the two references for the same structures:

| Class | Rank agreement, 25 GPa | Rank agreement, 150 GPa | MAE vs MatPES, 25 / 150 GPa (meV/atom) |
|---|---|---|---|
| Non-lanthanide | 0.69 | 0.97 | 114 / 1,010 |
| Lanthanide | 0.15 | 0.80 | 762 / 7,131 |

For lanthanide compounds the references therefore disagree strongly, especially at low pressure.

**Pre-registered replication (E010).** The protocol was committed before any outcome existed; raw outputs were sealed before analysis; and every primary estimate was reproduced to four decimals by an independently written check. Table 10 lists the five primary decisions together.

**Table 10.** Primary decisions of the pre-registered replication E010 (MACE-MP-0, WBM-MatPES labels, 19,239 structures). One-sided α = 0.01 each (Bonferroni over five); 95% intervals; 2,000 resamples grouped by chemical system. The lookup was fitted on the Alexandria test split.

| ID | Statistic | Class | Effect [95% CI] | Verdict | Reference-specific reading |
|---|---|---|---|---|---|
| H1-N | *B*(150) − *B*(25) of *u*<sub>lat</sub> | non-lanthanide (9,253) | +0.253 [+0.177, +0.328] | rise established; blindness not replicated | explained by per-element reference offsets at 25 GPa; flat after alignment (post hoc) |
| H1-L | *B*(150) − *B*(25) of *u*<sub>lat</sub> | lanthanide (9,986) | +0.312 [+0.262, +0.362] | rise established | persists after offset alignment and on Alexandria labels (post hoc) |
| H3 | H1-L − H1-N | — | +0.059 [−0.032, +0.147] | inconclusive | — |
| H2-N | mean *B*(lookup) − *B*(*u*<sub>lat</sub>) | non-lanthanide | +0.269 [+0.217, +0.318] | lookup better | references agree after offset alignment; the lookup carries Alexandria offsets, smaller than for lanthanides |
| H2-L | mean *B*(lookup) − *B*(*u*<sub>lat</sub>) | lanthanide | −0.169 [−0.207, −0.134] | *u*<sub>lat</sub> better | lookup carries Alexandria-specific offsets; reference-confounded |

**Reading the replication.**
- **Non-lanthanide compounds** (references agree closely after offset alignment):
  - The ordering transfers: uncertainty is weak, and the lookup and strain beat it. The raw pressure trend does not (flat on Alexandria, rising on WBM-MatPES), but it does after offset alignment.
  - The labelled lookup beats uncertainty.
  - Strain (measured from 25 GPa, as WBM-MatPES has no 0 GPa geometry) beats uncertainty by +0.36 [+0.31, +0.41] in mean within-pressure Spearman (pre-specified secondary analysis).
- **Lanthanide compounds:**
  - Uncertainty beats the lookup, and strain beats uncertainty by less (−0.13 [−0.17, −0.10], i.e. uncertainty ahead).
  - But a reference-specific lookup carries Alexandria's per-element offsets, which differ strongly from WBM-MatPES's for lanthanides; it is not a fair comparator across references.
- **Offset-removed label.** Against the pressure-differenced error |e(*P*) − e(25)|, which removes each material's offset, *u*<sub>lat</sub> rises from 50 to 150 GPa in both classes: 0.06 → 0.20 (non-lanthanide) and 0.49 → 0.59 (lanthanide) (pre-specified secondary analysis). Its association with lanthanide error growth is therefore not only a constant reference offset.
- **Per-element offset alignment (post hoc; Supplementary S14.5).** Per pressure, we regressed the per-atom difference between the references' errors on element atom fractions, on the E005 materials, and applied the fit to the disjoint E010 materials. Both a least-squares and a robust (Huber) fit were specified in the committed script; neither was designated primary before running. We report the Huber fit as primary because the reference difference is heavy-tailed: on a median-based out-of-sample R², the Huber fit explains 0.73–0.94 of the lanthanide and 0.37–0.85 of the non-lanthanide difference, while the least-squares fit is driven by catastrophic errors (median-based R² below zero at ≥ 100 GPa in both classes) and lowers lanthanide rank agreement. Squared-error R² is low for both fits at high pressure (Huber ≤ 0.08 for lanthanides at ≥ 100 GPa), so the catastrophic tail is not element-additive. An earlier unweighted version (in a previous draft) was wrong.
  - **Agreement.** After robust alignment, the rank agreement of signed errors rises to 0.97–0.98 for non-lanthanide and to 0.61 (25 GPa) – 0.92 (150 GPa) for lanthanide compounds (raw 0.15–0.80). The remaining lanthanide error ratio is 2.0–3.0×. For the typical structure, most of the reference disagreement is therefore per-element offsets, with a structure-specific remainder for lanthanides.
  - **Uncertainty trends.** On aligned labels, *B*(150) − *B*(25) is −0.05 [−0.12, +0.02] for non-lanthanide compounds (Alexandria: −0.025 [−0.10, +0.04]) and +0.25 [+0.20, +0.31] for lanthanide compounds (Alexandria: +0.33 [+0.27, +0.39]). With the least-squares fit, the lanthanide rise disappears (+0.03 [−0.04, +0.09]), so this conclusion depends on the robust fit.
  - **Lanthanide ranking.** At 150 GPa, *u*<sub>lat</sub> ranks lanthanide errors at 0.57 on aligned WBM-MatPES labels and 0.51 on Alexandria labels for the same structures and scores (0.52 in Table 6, with *u* at the Alexandria geometry).
- **The 0 GPa step** for non-lanthanide compounds (Section 4.2) cannot be tested on WBM-MatPES, which has no 0 GPa structures.

**Answer to RQ4.**
- The two references differ mainly by per-element offsets. Raw, these offsets distort uncertainty trends at low pressure (the spurious non-lanthanide rise in E010) and any comparison with a reference-specific baseline.
- After robust alignment, the conclusions agree under both references: weak, flat ranking for non-lanthanide compounds; rising, moderate ranking for lanthanide compounds. The non-lanthanide conclusion holds under every alignment we tried; the lanthanide one requires an outlier-resistant fit. A structure-specific remainder (rank agreement 0.61 at 25 GPa, error ratio 2–3×) and the catastrophic tail are not explained by per-element offsets. Reference choice matters for absolute errors and calibration (Section 4.6).

## 4.6 RQ5: Can calibrated intervals follow compression?

**Pooled versus per-pressure calibration (secondary; Table 11, Fig. 7).**
- **Pooled intervals** are conservative at low pressure and under-cover at 150 GPa: 0.85 [0.84, 0.87] for MACE-MP-0 and 0.82 [0.81, 0.83] for ORB-v3 with *C*, and 0.65 and 0.71 without any score.
- **Per-pressure calibration** gives 0.89–0.92 at every pressure, as it must under within-pressure exchangeability. The cost is width: MACE-MP-0's median half-width grows from 51 meV/atom at 0 GPa to 1.8 eV/atom at 150 GPa.
- **Calibration quality.** The expected normalized calibration error ranges over 0.13–0.24 for MACE-MP-0 with *C* (baseline 0.18–0.29) and over 0.10–1.12 for ORB-v3 with *C* (baseline 0.04–1.02), so ORB-v3's intervals are poorly scaled at some pressures even where coverage is nominal.

**Table 11.** Coverage of 90% conformal intervals on |ΔE| (test split; quantile on validation). Brackets: 95% grouped-bootstrap interval at 150 GPa.

| Model | Score | Calibration | 0 GPa | 50 | 100 | 150 |
|---|---|---|---|---|---|---|
| MACE-MP-0 | none | pooled | 1.00 | 1.00 | 0.88 | 0.65 [0.63, 0.67] |
| MACE-MP-0 | *u*<sub>lat</sub> | pooled | 0.90 | 0.93 | 0.89 | 0.84 [0.82, 0.85] |
| MACE-MP-0 | *C* | pooled | 0.89 | 0.93 | 0.90 | 0.85 [0.84, 0.87] |
| MACE-MP-0 | *C* | per pressure | 0.91 | 0.90 | 0.90 | 0.89 [0.88, 0.91] |
| ORB-v3 | none | pooled | 0.98 | 0.98 | 0.91 | 0.71 [0.69, 0.72] |
| ORB-v3 | *u*<sub>conf</sub> | pooled | 0.93 | 0.96 | 0.90 | 0.79 [0.78, 0.81] |
| ORB-v3 | *C* | pooled | 0.89 | 0.95 | 0.91 | 0.82 [0.81, 0.83] |
| ORB-v3 | *C* | per pressure | 0.89 | 0.91 | 0.92 | 0.90 [0.89, 0.91] |

![](figures/fig9_coverage.png)
**Figure 7.** Coverage of 90% split-conformal intervals on the test split (secondary), calibrated over all pressures (solid) or per pressure (dashed). Band: 95% grouped-bootstrap interval.

**Transfer to unseen pressures (E004, pre-registered after exploration; Table 12, Fig. 8).** Calibration was restricted to ≤ 100 GPa.

- **MACE-MP-0 met both criteria.**
  - The pre-registered scale (cross-model deviation + log *u* + δ) covered 0.921 [0.911, 0.931] at 125–150 GPa, with the lowest mean interval score (IS) when catastrophic errors are included.
  - Excluding errors above 10 eV/atom, its mean IS is 1.7 eV/atom against 3.1 for nearest-pressure calibration; deviation alone is marginally lower (1.6) but under-covers.
  - Its median IS (1.05 eV/atom) is higher than that of the narrow, under-covering constant interval (0.64), as expected for a criterion that rewards narrowness.
- **ORB-v3 missed the coverage criterion** (0.825 < 0.85). Its paired interval-score difference from nearest-pressure calibration is −9 meV/atom [−22, +4], so it is not better on that criterion either.
- **Paired differences for MACE-MP-0** (pre-registered scale minus comparator; 1,000 chemical-system resamples) exclude zero for every comparator: −5,202 [−6,671, −4,028] meV/atom against nearest-pressure calibration and −1,434 [−2,009, −957] against deviation alone (`research/results/e004_paired_is.json`).
- **Components.** For MACE-MP-0, deviation alone covered 0.787 and the model's own features alone (log *u*, δ, pressure) 0.845; only their combination reached 0.921. A pooled isotonic scale on *u* covered 0.744 (MACE-MP-0) and 0.669 (ORB-v3).
- **Interpretation.** Extrapolated calibration for MACE-MP-0 needed both a more accurate model's prediction (Section 4.7) and its own uncertainty. Neither alone sufficed.

**Table 12.** Calibration transfer to unseen pressures: 90% intervals calibrated at ≤ 100 GPa, evaluated on test structures at 125–150 GPa. IS: interval score in meV/atom; lower is better.

| Model | Scale | Coverage [95% CI] | Mean IS [95% CI] | Median IS | Mean IS excl. > 10 eV | Verdict |
|---|---|---|---|---|---|---|
| MACE-MP-0 | constant | 0.485 | 12,914 | 638 | 6,176 | comparator |
| MACE-MP-0 | own uncertainty, pooled | 0.744 [0.730, 0.759] | 9,563 [7,646, 11,882] | 1,069 | 3,429 | comparator |
| MACE-MP-0 | nearest pressure | 0.817 [0.803, 0.829] | 9,010 [7,197, 11,253] | 1,369 | 3,101 | comparator |
| MACE-MP-0 | pressure-linear | 0.904 [0.893, 0.915] | 10,170 [8,166, 12,475] | 3,663 | 3,966 | comparator |
| MACE-MP-0 | deviation alone | 0.787 | 5,242 | 753 | 1,646 | comparator |
| MACE-MP-0 | own features (log *u*, δ, *P*) | 0.845 | 9,479 | 1,607 | 3,384 | comparator |
| MACE-MP-0 | own features without *P* (log *u*, δ) | 0.702 | 10,372 | 1,052 | 4,164 | comparator |
| MACE-MP-0 | **deviation + log *u* + δ** | **0.921 [0.911, 0.931]** | **3,808 [3,054, 4,730]** | 1,053 | 1,668 | **supported** |
| ORB-v3 | own uncertainty, pooled | 0.669 [0.653, 0.682] | 566 [532, 605] | 221 | 566 | comparator |
| ORB-v3 | nearest pressure | 0.830 [0.817, 0.841] | 471 [442, 505] | 305 | 471 | comparator |
| ORB-v3 | pressure-linear | 0.751 [0.736, 0.764] | 498 [468, 536] | 236 | 498 | comparator |
| ORB-v3 | own features (log *u*, δ, *P*) | 0.762 | 490 | 235 | 490 | comparator |
| ORB-v3 | **deviation** | **0.825 [0.814, 0.837]** | **461 [433, 493]** | 294 | 461 | **coverage criterion not met** |

![](figures/fig13_transfer.png)
**Figure 8.** Coverage of 90% intervals calibrated at ≤ 100 GPa (test split; pre-registered after exploration). Shaded: pressures absent from calibration. (a) MACE-MP-0. (b) ORB-v3.

**Transfer across references (E005, exploratory).**
- **Setup.** MACE-MP-0 intervals calibrated on Alexandria labels, using *C*, were evaluated on WBM-MatPES labels for the test chemical systems.
- **All structures.** They covered 0.38–0.84 per pressure (per-pressure calibration), lowest at 25 GPa.
- **Non-lanthanide compounds.** Coverage was 0.60–0.89.

**Answer to RQ5.**
- Calibration must follow pressure: pooled intervals fail at the extremes and per-pressure intervals work.
- Transfer to unseen pressures succeeded for one model, with help from a more accurate second model.
- Calibration does not transfer across DFT references, even where ranking does.

## 4.7 Exploratory analyses

**Cross-model deviation measures relative accuracy (Table 13, Fig. 9).**
- **Ranking skill.** Deviation of MACE-MP-0 from the other two models ranks its errors far better than its own uncertainty (*B* up to 0.97).
- **Why.** Because *D*<sub>m|j</sub> = |ΔE<sub>m</sub> − ΔE<sub>j</sub>|, a judge reveals the judged model's error only where the judge is more accurate:
  - ORB-v3 fails as a judge of MACE-MP-0 at 0 GPa, where it is less accurate, and succeeds increasingly as MACE-MP-0's errors grow;
  - MatterSim, the most accurate model, is the best judge of both.
- **Overlap.** Both judges have Alexandria provenance in their training data, which may inflate their skill.
- **Conclusion.** Deviation is a proxy for the error of the less accurate model against the reference, not an estimate of uncertainty.

**Table 13.** Single-judge deviation: within-pressure Spearman correlation with the judged model's |ΔE| (test split; exploratory). Brackets: energy MAE of judge versus judged model (meV/atom).

| Judged model | Judge | 0 GPa | 50 | 100 | 150 |
|---|---|---|---|---|---|
| MACE-MP-0 | ORB-v3 | −0.02 (78 vs 31) | 0.70 | 0.90 | 0.95 (182 vs 2,018) |
| MACE-MP-0 | MatterSim | 0.73 (12 vs 31) | 0.80 | 0.94 | 0.98 (75 vs 2,018) |
| ORB-v3 | MACE-MP-0 | 0.75 (31 vs 78) | 0.35 | 0.44 | 0.35 (2,018 vs 182) |
| ORB-v3 | MatterSim | 0.94 (12 vs 78) | 0.58 | 0.66 | 0.75 (75 vs 182) |

![](figures/fig12_baselines.png)
**Figure 9.** Within-pressure Spearman correlation with |ΔE| on the test split (exploratory) for each model's own uncertainty, the chemistry × pressure lookup and deviation from the other models. (a) MACE-MP-0. (b) ORB-v3.

**Shared error across architectures (confirmatory; not supported).**
- The pre-registered hypothesis R1, that high-pressure error is dominated by a component shared across models trained on disjoint data, was not supported. The shared fraction *S*<sub>b</sub> did not rise with pressure (trend −0.32 [−0.39, 0.00]).
- This metric tends to 0.5 for any correlation when error variances differ greatly (here by a factor of 45–3,270). Scale-free versions also show no rising shared error (Supplementary S10).

**Other analyses (Supplementary S6, S9 and S10).**
- **Error decomposition.** MACE-MP-0's error variance is 70% residual and 27% material offset.
- **Class imbalance.** At 150 GPa, low MACE-MP-0 uncertainty finds the few reliable structures at 2.5–3.0 times the chance rate.
- **Selective DFT recomputation.** Recovering 80% of failures with *C* requires recomputing 74.9% of structures, against 75.4% for the frozen baseline and 80% at random.
- **Polymorph ordering.** Wrong orderings rise with pressure for MACE-MP-0 (21% → 36%), and the larger uncertainty of a pair flags them modestly (AUROC 0.64).

# 5. Discussion

## 5.1 Principal findings

For the two universal potentials with native uncertainty, we find:

- **Ranking does not decline from 25 to 150 GPa.** This holds for MACE-MP-0's latent-distance uncertainty under two DFT references, including a pre-registered replication. For non-lanthanide compounds, however, ranking is weak throughout.
- **It is mostly composition and compression.** The ranking largely reflects composition and how much a material's error grows under compression.
- **Strain is the better warning for non-lanthanide compounds**, even when computed from the model's own relaxations. Uncertainty adds a small-to-modest increment to it.
- **Uncertainty is the better warning for lanthanide compounds in the pre-registered test**, where the model's own strain agrees less with DFT strain; this result weakens to an inconclusive interval when collapsed or non-converged relaxations are excluded.
- **Distinct value in the tail.** Uncertainty flags catastrophic failures that strain misses.
- **ORB-v3's confidence head** does not rank energy errors on its own.
- **Reference dependence.** The two DFT references differ mainly by per-element offsets for the typical structure. Raw, these offsets create a spurious non-lanthanide trend; after robust alignment the ranking conclusions agree, the lanthanide one only under outlier-resistant fits.
- **Calibration** must follow both pressure and reference.

## 5.2 Why "not blind" is a weak result under compression

The question with which this study began, whether uncertainty "goes blind" under compression, has a well-supported answer that is largely uninformative.

- **Why ranking survives.** When errors grow with compression and depend on composition, any score correlated with compression or composition will rank them, and the ranking can improve as errors spread. MACE-MP-0's latent distance is such a score: half of its variance is explained by which elements are present.
- **The fairer test.** It asks whether uncertainty adds to signals the user already has. Against strain, the answer is a small-to-modest increment (+0.02 to +0.07), near the threshold we fixed beforehand and sensitive to model form. Which signal is the better stand-alone warning depends on chemistry: strain for non-lanthanide compounds, uncertainty for lanthanide compounds once strain must come from the model itself.
- **A related trap: pooled metrics.** When the failure rate rises with pressure, pooled metrics reward any score that recognises pressure. ORB-v3's pooled detection gain arose largely this way.
- **A methodological warning.** A permutation control that seemed to rule out pressure tracking was empty because most of its groups contained one structure.

## 5.3 What uncertainty is good for

The top decile of MACE-MP-0's latent distance captured 96% of errors above 10 eV/atom, where strain captured half. Extreme latent distances flag structures far from the training data in composition and environment, where a potential can fail completely. That is a useful screening function for high-pressure workflows. Three caveats apply:
- these failures concentrate in Y and four lanthanides;
- for non-lanthanide compounds, strain from the model's own relaxations ranks the bulk of errors better;
- precision is low (8%), so it is a screen for DFT re-checks, not a classifier.

## 5.4 Reference dependence

Every uMLIP benchmark measures error against one DFT reference, and uncertainty results inherit the reference's choices. For lanthanide compounds, MACE-MP-0's signed errors under two PBE references agreed at only 0.15 at 25 GPa, and errors against the second reference were 17 times larger for the same structures. The references differ in Hubbard *U*, PAW setups and energy corrections, which matter most for localised *f* electrons. For the typical structure, most of the difference is a per-element offset: removing it with a robust fit raised agreement to 0.61–0.92 and removed a spurious non-lanthanide rise in uncertainty ranking that the pre-registered replication had established. Evaluations of uMLIP uncertainty against more than one reference should therefore align per-element offsets before comparing trends, and should report how the alignment is fitted, since a non-robust fit gave a different lanthanide result.

## 5.5 Implications for calibration

- **Across pressures.** Coverage obtained over a range of pressures does not hold at its extremes, and per-pressure calibration restores it.
- **Without labels at the target pressure.** A scale that borrows a more accurate model's prediction extrapolated for MACE-MP-0 but not for ORB-v3. A general method for calibration under pressure extrapolation remains open, for example likelihood-ratio weighting [20] or feature-conditioned quantiles [7] with an explicit pressure model.
- **Across references.** Intervals calibrated on one reference under-covered on the other, even for non-lanthanide compounds where ranking transferred. Calibration is a property of the model–reference pair, not of the model.

## 5.6 Limitations

- **Evaluation geometry.**
  - Errors and scores were evaluated at DFT-relaxed geometries.
  - Strain was computed from DFT volumes in the main analyses; strain from the model's own relaxations was tested on 240 materials for MACE-MP-0 only (Section 4.4.1).
  - The pressure-mismatch feature is unavailable after a model relaxation, which is why it was excluded from practical conclusions.
- **Models.** Only two models with native uncertainty were analysed. Head variance on a frozen backbone is not an independent ensemble. The second reference was evaluated for MACE-MP-0 only.
- **Status of the evidence.**
  - The analyses of what uncertainty captures and adds (RQ2, RQ3) are exploratory and used a reused test split.
  - The pre-registered replication used materials whose first-reference outcomes had been seen, so it is a hypothesis-informed replication, not an independent confirmation; one of its verdicts (the non-lanthanide rise) was explained post hoc by reference offsets.
  - E011 used the reused test split, 120 materials per class, and MACE-MP-0 only.
  - The blindness gate was a post-freeze amendment to protocol v6.
- **Dataset coverage.** Cells have at most six atoms, and pressures are discrete steps of 25 GPa up to 150 GPa. The second reference has no 0 GPa data, so the non-lanthanide step between 0 and 25 GPa was not replicated.
- **Training-data overlap.** At least 13.8% of benchmark materials are starting structures in ORB-v3's training data, and MatterSim's training data include Alexandria; this affects the cross-model analyses.
- **Labelled baseline.** The chemistry lookup needs labels at the pressure of use. It measures information content and is not a deployable label-free method.

## 5.7 Future research

- **Strain from model relaxations.** Extend the E011 test to more materials and models, and evaluate errors at the model's own geometry.
- **Lanthanides.** Separate model error from reference error with a third reference or higher-level calculations on a subset.
- **More architectures.** Evaluate architectures with native uncertainty and controlled training data under a frozen protocol, on an evaluation set not seen before.
- **Beyond energies.** Extend to forces, stresses, finite temperature and transition pressures, and test uncertainty-guided active learning directly.

# 6. Conclusion

We asked what the uncertainty estimates of two universal interatomic potentials capture under compression to 150 GPa, and what they add to signals that are already available.
- **Ranking.** MACE-MP-0's latent distance does not lose its ranking ability from 25 to 150 GPa, but that ability largely reflects composition and the growth of error under compression.
- **Non-lanthanide compounds.** Compression strain, even from the model's own relaxations, is the better warning, and uncertainty adds a modest increment to it.
- **Lanthanide compounds.** Uncertainty is the better label-free warning in the pre-registered test, though not robustly (Section 4.4.1); its ranking rises with pressure under both references after robust offset alignment (post hoc).
- **Catastrophic failures.** Uncertainty's clearest distinct value is in flagging them.
- **ORB-v3.** Its confidence head does not rank energy errors on its own.
- **Calibration.** It must be done at the pressure, and against the reference, of use.

We recommend that evaluations of uMLIP uncertainty under any physical shift:
- report within-condition metrics;
- test incremental value against label-free descriptors of the shift and against composition;
- check that permutation controls permute;
- examine reference dependence before attributing errors to the model.

# Use of AI tools

This work was carried out with extensive assistance from an AI coding and writing assistant (Anthropic's Claude, used through Claude Code). Under the author's direction, the assistant wrote and ran most of the analysis code, drafted and revised the manuscript text, and generated the figures. The reviews and numerical audits referred to in this paper (two reviews of earlier drafts, and a final audit and re-audit) were performed by separate instances of the same AI assistant, given the repository and instructed to check the claims independently; they were not human peer reviews. The author defined the research question, approved the protocols before they were frozen, decided how to respond to each review, and takes full responsibility for the content. All numerical results can be reproduced from the code and result files in the repository.

# Data and code availability

The Alexandria high-pressure benchmark (CC-BY-4.0), WBM-MatPES, MPtrj and OMat24 are public. The project repository (https://github.com/Anushrutghi/pressure-blind-uq) contains:
- all code;
- the frozen protocol documents, with the commit and time of each original git tag (`protocol-v6`, `baseline-freeze`, `protocol-v7-E004`, `protocol-E007`, `protocol-E011`) listed in `PROVENANCE.md`; the full original history containing these tags is archived as a git bundle;
- the experiment registry;
- the sealed raw outputs of the replication, with checksums;
- per-structure predictions and scores, and result files;
- checkpoint identifiers and dependency versions;
- a reproduction guide.


# Appendix A. Protocol deviations and post-hoc changes

| # | Item | Status | Effect on claims |
|---|---|---|---|
| A1 | Blindness gate (RQ1) added after the `protocol-v6` tag (amendment ce1322f) | Disclosed as a post-freeze amendment | RQ1 on Alexandria is not described as confirmatory |
| A2 | v6 analyses R4 and S1 and the four-of-five-models rule not carried out (two scored models) | Deviation | No claim of generality across architectures |
| A3 | Conformal procedure redesigned after an earlier version had been evaluated on test | Disclosed; earlier results superseded | Per-pressure coverage reported as a check |
| A4 | E004 protocol committed after exploratory cross-model results on test existed | Disclosed | E004 described as pre-registered after exploration |
| A5 | Shared-error metric found to be scale-sensitive after the test | Disclosed; scale-free versions exploratory | R1 conclusion unchanged |
| A6 | Lanthanide stratification (E009) post hoc | Exploratory; the 25–150 GPa trend then tested prospectively in E010 | The 0 GPa step and all stratified Alexandria results remain exploratory |
| A7 | E010: no deviations from protocol `protocol-E007` | — | — |
| A8 | Incremental-value analysis: pressure mismatch classified as label-free in the plan, corrected post hoc to strain-only (D4.1), with the corrected analysis committed before it was run | Post-hoc correction | Practical conclusions use the strain-only analysis; both are reported |
| A9 | Incremental analysis repeated on WBM-MatPES not feasible (no stored stresses, no 0 GPa geometry) | Plan item dropped | Reference robustness of incremental value rests on E010 secondary S2 |
| A10 | Two evaluation-code bugs fixed before the test split was opened; MatterSim package version changed between runs (same checkpoint) | Disclosed | None known |
| A11 | E011 (model-relaxed strain): protocol tagged before any relaxation; raw outputs committed before the single analysis run; no deviations | Pre-registered exploratory | Practical strain claim restricted to non-lanthanide compounds |
| A12 | After the second review: nonlinear sensitivity of incremental value, catastrophic-tail robustness, per-element offset alignment between references | Post hoc, exploratory; the nonlinear and corrected (stoichiometry-weighted) alignment code was committed before running, the latter after the auditor's alignment results were known; the tail analysis and the first, superseded alignment were committed together with their results. Huber was chosen as the primary alignment fit after both fits were seen | Incremental value reported as a range; tail and reference results qualified |
| A13 | Errors in an earlier draft corrected after an AI-performed numerical audit: "per-element offsets" label (actually material offsets), reference MAE ratio, ORB-v3 head wording, non-lanthanide 25–150 GPa trend | Corrected | Wording of RQ2–RQ4 answers |
| A14 | Earlier-draft alignment (unweighted per-element means) wrong; replaced by a stoichiometry-weighted fit | Corrected; superseded version kept in Supplementary S14.4 | E010 H1-N reinterpreted as an offset artefact; lanthanide alignment result estimator-dependent |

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
