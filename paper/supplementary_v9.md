---
title: "Supplementary Information — What Do the Uncertainty Estimates of Two Universal Interatomic Potentials Capture Under Compression?"
authors: "Anushrut Ghimire"
affiliation: "Independent researcher"
date: "December 2026 · Preprint, version 9"
keywords: "S1 dataset · S2 models · S3 preprocessing · S4 definitions · S5 protocols · S6 pressure-wise results · S7 resampling · S8 calibration · S9 robustness · S10 negative results · S11 reproducibility · S12 information content · S13 second reference · S14 post-review analyses"
---

::: abstract
This document contains the information needed to reproduce and independently inspect the analyses of the main text. Analysis categories follow main-text Table 3: confirmatory (protocol v6), pre-registered gate (post-freeze amendment), secondary (pre-listed in v6), pre-registered after exploration (protocol v7-E004), pre-registered hypothesis-informed replication (protocol E007, registry E010) and exploratory. Every number traces to a result file in `results/` or `research/results/` and to a line in the experiment registry `research/EXPERIMENT_REGISTRY.csv`.
:::

# S1. Complete dataset statistics

**Table S1.** Splits (chemical-system-disjoint; 40/20/40 at random over chemical systems).

| | Calibration | Validation | Test | Total |
|---|---|---|---|---|
| Chemical systems | 3,193 | 1,596 | 3,193 | 7,982 |
| Materials | 3,687 | 1,828 | 3,640 | 9,155 |
| Structures | 25,809 | 12,796 | 25,480 | 64,085 |
| Structures per pressure | 3,687 | 1,828 | 3,640 | 9,155 |

**Table S2.** Composition and size.

| Quantity | Value |
|---|---|
| Elements present | 85 (up to Z = 94) |
| Materials by number of elements | 1: 19; 2: 1,028; 3: 5,743; 4: 2,359; 5: 5; 6: 1 |
| Atoms per cell | 1–6 (median 5) |
| Pressures | 0, 25, 50, 75, 100, 125, 150 GPa (every material at every pressure) |
| Topology-preserving subset E1 | 71% of structures at 25 GPa, 47% at 150 GPa |
| Structures with δ<sub>max</sub> > 0 (MPtrj reference) | 31% at 0 GPa; essentially all above 50 GPa |
| Failure prevalence (\|ΔE\| > 25 meV/atom), test | MACE-MP-0 34% (0 GPa) → 96% (150 GPa); ORB-v3 64–93% |

![](figures/fig5_signals.png)
**Figure S1.** (a) Compression novelty δ<sub>max</sub> relative to MPtrj (median and 10–90% range). (b) Fraction of structures keeping their 0 GPa topology (subset E1). Calibration split.

**Second reference (WBM-MatPES).** For the test-split chemical systems, 18,980 WBM-MatPES structures at 25–150 GPa were evaluated with MACE-MP-0 (main-text Section 4.7).

# S2. Model configurations and versions

**Table S3.** Models, versions and checkpoints (as logged in `registry/runs.jsonl`).

| Model | Package / version | Checkpoint | Precision | Hardware |
|---|---|---|---|---|
| MACE-MP-0 medium | mace-torch 0.3.12 | `20231203mace128L1_epoch199model` (SHA-256 prefix 01bfe22100139f42) | float64 | laptop CPU and Kaggle T4 |
| ORB-v3 conservative-inf-omat | orb-models v0.7.0 | `orb_v3_conservative_inf_omat` | float32-highest | Kaggle T4 |
| MatterSim v1 5M | mattersim 1.2.5 (calibration), 1.2.3 (test) | `MatterSim-v1.0.0-5M.pth` | float32 | Kaggle T4 |
| CHGNet (feasibility only) | chgnet 0.3.8 | `0.3.0` (412,525 parameters) | float32 | laptop CPU |

Uncertainty components: MACE latent reference of 5,000 MPtrj frames (*k* = 5); five MLP heads on mean-pooled descriptors for *V*<sub>seed</sub>; δ references of 200,000 frames of MPtrj (MACE-MP-0, MatterSim proxy) and of the OMat24 AIMD validation subsets (ORB-v3).

**CHGNet feasibility.** CHGNet runs on the available CPU at 0.07–0.16 s per structure (median, while another job occupied the CPU) with a peak memory of 554 MB, so the full test split would take about an hour. It predicts energy, forces, stress and magnetic moments, and exposes atom features for a latent-distance score, but has no native uncertainty, and was trained without dropout (so MC dropout is not valid). It is trained on MPtrj, the same data as MACE-MP-0, so it would add architectural but not training-data diversity. It was not evaluated; a draft protocol is in S5.

# S3. Data preprocessing details

- **Energy.** Benchmark files store enthalpy *H*; energy *E* = *H* − *PV* with *P* the target pressure and *V* the cell volume (1 eV/Å<sup>3</sup> = 160.218 GPa).
- **Stress.** VASP stresses were converted to the tension-positive convention; a unit test checks that −tr σ/3 recovers the target pressure.
- **Topology subset E1.** A structure at *P* > 0 belongs to E1 if pymatgen's StructureMatcher (ltol 0.2, stol 0.3, angle tolerance 5°, scaled) matches it to its own 0 GPa structure and its CrystalNN coordination multiset is unchanged.
- **Secondary label.** Training data and benchmark use different DFT settings, which shift errors by an element-dependent constant. A secondary label subtracts per-element offsets fitted by least squares on calibration data at 0 GPa only. Verdicts use the primary label.
- **Missing values.** 1.6% of structures contain an element absent from the MACE latent reference; they receive *u*<sub>lat</sub> = ∞ (ranked as most uncertain) and are retained. In isotonic calibration, non-finite scores take the calibration median. No structure was excluded for any model.
- **Second reference.** WBM-MatPES entries were assigned to splits by chemical system ("-".join(sorted elements)); only test-split systems were scored. Labels are *H*<sub>pred</sub> − *H*<sub>DFT</sub> per atom at the MatPES-relaxed geometry; at fixed geometry and pressure this equals the energy error.

# S4. Mathematical definitions

Let *e*<sub>s</sub> = |ΔE<sub>s</sub>| be the absolute energy error per atom of structure *s*, *P*(*s*) its pressure and *g*(*s*) its chemical system.

- **Latent distance.** *u*<sub>i</sub> = (1/*k*) Σ<sub>n=1..k</sub> ‖*h*<sub>i</sub> − *h*<sub>(n)</sub>‖, the mean distance from atom *i*'s MACE invariant descriptor *h*<sub>i</sub> to its *k* = 5 nearest same-element reference descriptors; *u*<sub>lat</sub>(*s*) = max<sub>i∈s</sub> *u*<sub>i</sub>.
- **Head variance.** *V*<sub>seed</sub>(*s*) = Var<sub>h=1..5</sub>[*f*<sub>h</sub>(*h̄*<sub>s</sub>)], with *f*<sub>h</sub> MLP heads (different seeds) on the mean-pooled descriptor *h̄*<sub>s</sub>.
- **ORB confidence.** *u*<sub>conf</sub>(*s*) = max<sub>i</sub> (or mean<sub>i</sub>) Σ<sub>b</sub> *p*<sub>ib</sub> *c*<sub>b</sub>, the expected bin centre of atom *i*'s 50-bin force-error classifier over 0–0.3 eV/Å.
- **Compression novelty.** δ<sub>i</sub> = max<sub>j: d<sub>ij</sub><6 Å</sub> max(0, 1 − *d*<sub>ij</sub>/*q*<sub>ab</sub>), *q*<sub>ab</sub> the 1st percentile of pair distances in the reference (fallback 0.9 × sum of covalent radii when fewer than 50 samples); δ<sub>max</sub>(*s*) = max<sub>i</sub> δ<sub>i</sub>.
- **Detector.** *C* = σ(β<sub>0</sub> + β<sub>1</sub>*z*<sub>u</sub> + β<sub>2</sub>*z*<sub>δ</sub> + β<sub>3</sub>*z*<sub>u</sub>*z*<sub>δ</sub>), *z*<sub>u</sub> = *z*(log *u*), *z*<sub>δ</sub> = *z*(δ<sub>max</sub>), standardised and fitted on calibration (frozen in `freeze.json`).
- **Chemistry × pressure lookup.** *L*(*z*, *P*) = mean{*e*<sub>s'</sub> : *s'* ∈ calibration, *P*(*s'*) = *P*, *z* ∈ *s'*}; score(*s*) = mean over distinct elements *z* of *s* of *L*(*z*, *P*(*s*)), with the pressure mean for unseen (*z*, *P*).
- **Cross-model deviation.** *D*<sub>m</sub>(*s*) = |ε<sub>m</sub>(*s*) − (1/2) Σ<sub>j≠m</sub> ε<sub>j</sub>(*s*)|, ε the predicted energy per atom; *D*<sub>m|j</sub>(*s*) = |ε<sub>m</sub>(*s*) − ε<sub>j</sub>(*s*)| = |ΔE<sub>m</sub>(*s*) − ΔE<sub>j</sub>(*s*)|.
- **Blindness index.** *B*(*P*) = Spearman(*u*, *e*) over structures with pressure *P*.
- **Shared fraction (R1).** *S*<sub>b</sub> = Var(*c*)/mean<sub>m</sub>Var(*r*<sub>m</sub>), *c* = (*r*<sub>1</sub> + *r*<sub>2</sub>)/2 for signed errors *r*. For correlation ρ and variance ratio *r*, *S*<sub>b</sub> = (1 + *r* + 2ρ√*r*)/(2(1 + *r*)) → 1/2 as *r* → ∞. Scale-free version *S*<sub>z</sub> on per-model, per-pressure standardised errors equals (1 + ρ)/2.
- **Normalised split conformal.** Nonconformity *R*<sub>s</sub> = *e*<sub>s</sub>/*s*(*x*<sub>s</sub>); for *n* validation scores, *q* = the ⌈(*n* + 1)(1 − α)⌉-th smallest *R*; interval [0, *q s*(*x*)]. Group-weighted: weights 1/|*g*| per structure. Group-level: *R*<sub>g</sub> = max<sub>s∈g</sub> *R*<sub>s</sub>, quantile over groups. Mondrian: separate *q* per pressure.
- **Interval score.** IS(*w*, *e*) = *w* + (1/α) max(0, *e* − *w*), α = 0.1.
- **Transfer scales.** log *s*(*x*) = *a* + **b**ᵀ*x* fitted by least squares on log(*e* + 10<sup>−4</sup>) over calibration structures with *P* ≤ *P*<sub>fit</sub>, with *x* = *P* (pressure-linear); (log *u*, δ, *P*); (log *u*, δ); log(*D* + 10<sup>−3</sup>); or (log(*D* + 10<sup>−3</sup>), log *u*, δ), where *D* is the deviation from the other scored model.

# S5. Complete experimental protocols

**Protocol v6 (confirmatory; git tag `protocol-v6`).** Hypotheses and criteria fixed before test data were seen:
- *Blindness:* a (model, score) pair is blind if the Spearman correlation of *B*(*P*) with *P* is negative and the 95% interval of *B*(150) − *B*(0) lies below zero; blindness is established if at least one model is blind on both E2 and E1 (evaluated on calibration).
- *R1:* the shared fraction *S*<sub>b</sub> rises with pressure for models trained on disjoint data.
- *R2:* ΔAUROC = AUROC(*C*) − AUROC(baseline) > 0 on test, 95% paired grouped bootstrap (2,000), Holm across models; safeguards: within-pressure AUROC and NC1 permutation; robustness grid S5 (108 settings, ≥ 80% agreement).
- Baseline selection on validation, then baseline and *C* frozen with a cryptographic fingerprint (tag `baseline-freeze`) before the test split was opened.

## S5.1 Protocol v7-E004 (pre-registered exploratory; tag `protocol-v7-E004`)


Written 2026-12-17 after the development run (`research/results/E004_extrap_dev.json`, validation only) and BEFORE any test-split evaluation of E004. Committed and tagged `protocol-v7-E004` before `python -m pbu.e004_extrap final` is run.

#### Question
Can a normalised split-conformal interval for |ΔE|, calibrated only on structures at P ≤ 100 GPa, keep 90% coverage at the unseen pressures 125 and 150 GPa?

#### Frozen procedure (code: pbu/e004_extrap.py at the tagged commit)
- Scale s(x) fitted on the calibration split at P ≤ 100 GPa (OLS on log|ΔE|).
- Conformal quantile on the validation split at P ≤ 100 GPa (structure-level, α = 0.10).
- Evaluation on the test split at 125 and 150 GPa ("unseen"); 0–100 GPa reported for reference.

#### Method selection (fixed from the development run, by a rule stated here)
Rule: per model, the scale with the lowest unseen interval score in development among those with development unseen coverage ≥ 0.80.
- MACE-MP-0 → `dev_feat` (dev: coverage 0.881, IS 4,098 meV/atom).
- ORB-v3 → `dev` (dev: coverage 0.838, IS 466 meV/atom).

Comparators (all reported): `const`, `iso_u` (revision-2 pooled method), `nearest_bin` (Mondrian at 100 GPa applied to unseen pressures), `lin_P`.

#### Success criteria for H2 (per model, test, unseen pressures pooled)
1. Coverage of the selected method ≥ 0.85; and
2. Its mean interval score is lower than both `nearest_bin` and `lin_P`.

H2 is supported for a model only if both hold; partially supported if only one holds; otherwise not supported. Results are reported whatever they are.

#### Known caveats (stated before the result)
- Development used P_fit = 75 GPa; the final uses 100 GPa, so the extrapolation distance differs (25–50 vs 25–75 GPa).
- `dev` uses the other scored model's prediction (MACE ↔ ORB), so the method needs two models; the judge models were trained on partly Alexandria-derived data (ORB-v3), which may help.
- The test split has been used for other exploratory analyses; E004 itself has never been evaluated on it.


**Development results (validation, calibration ≤ 75 GPa, evaluation at 100–150 GPa).** Table S4 lists all candidate scales; the selection rule picked `dev_feat` for MACE-MP-0 and `dev` for ORB-v3.

**Table S4.** Development run of the transfer test (validation split; not test).

| Scale | MACE-MP-0 coverage | MACE-MP-0 IS (meV/atom) | ORB-v3 coverage | ORB-v3 IS (meV/atom) |
|---|---|---|---|---|
| constant | 0.426 | 10,084 | 0.538 | 705 |
| own uncertainty (isotonic) | 0.674 | 8,324 | 0.607 | 634 |
| nearest pressure | 0.732 | 7,966 | 0.738 | 542 |
| pressure-linear | 0.905 | 7,637 | 0.499 | 747 |
| log *u*, δ, *P* | 0.839 | 7,205 | 0.504 | 742 |
| log *u*, δ | 0.653 | 8,251 | 0.520 | 725 |
| deviation | 0.588 | 6,461 | **0.838** | **466** |
| deviation + log *u* + δ | **0.881** | **4,098** | 0.737 | 500 |

## S5.2 Draft protocol E008 (CHGNet; not frozen, not run)

Status: DRAFT (not frozen, not run). Freeze = commit + tag `protocol-v7-E008` before any test-split CHGNet output is computed.

**Research question.** Holding training data fixed (MPtrj), does a second architecture (CHGNet) show the same pressure behaviour of latent-distance uncertainty as MACE-MP-0, and does cross-model deviation lose its power when the judge shares the training data?

**Hypotheses.**
- H8a (architecture-independence): within-pressure B(P) of CHGNet's latent distance rises with pressure as for MACE (B(150) − B(0) > 0) and does not exceed the E001 chemistry prior.
- H8b (judge independence): for MACE errors, deviation from CHGNet (same data) ranks errors worse than deviation from ORB-v3 (different data), at every pressure ≥ 50 GPa.

**Dataset / split.** Alexandria-HP v6 test split (25,480 structures; CHGNet never evaluated on it; no tuning on it) and WBM-MatPES test chemsys (external reference). Calibration split only for the chemistry prior and any scale fitting.

**Uncertainty methodology (fixed in advance).** u_lat^CHGNet = max over atoms of the mean Euclidean distance to k = 5 same-element nearest neighbours among CHGNet atom features (64-d) of the same 5,000 MPtrj frames used for MACE (seed 20261216). No hyperparameter tuning. MC dropout excluded (invalid).

**Baselines.** Chemistry prior (E001); MACE u_lat; random; cross-model deviation from each other model.

**Statistics.** Within-pressure Spearman and AUROC (F-abs, 25 meV/atom); grouped bootstrap over chemical systems (2,000); paired differences for H8b; Holm across the 5 pressures ≥ 50 GPa for H8b.

**Success / failure.** H8a supported if the B(150) − B(0) CI > 0; "uncertainty adds beyond chemistry" only if rank-average(prior, u) − prior CI > 0. H8b supported if the paired difference CI < 0 at ≥ 4 of 5 pressures after Holm. Otherwise not supported; reported regardless.

**Limitations.** Same training data as MACE (by design); float32; no native uncertainty; MPtrj–Alexandria overlap unquantified; test split previously used for other analyses (not for CHGNet).


# S6. Additional pressure-wise results

## S6.1 Forces, stress and error decomposition (exploratory)


**The ORB-v3 head works on its own target.** Recomputing the blindness index with force error as the target changes the verdict for ORB-v3 (Fig. S2a):
- its confidence head ranks force RMSE well (*B* = 0.55–0.59) at every pressure, with no decline (*B*(150) − *B*(0) = +0.02 [−0.02, +0.05]);
- it is silent about energy error;
- for pressure error, it becomes *negatively* correlated under compression (*B* from 0.17 to −0.22, difference −0.39 [−0.44, −0.34]).

This drift formally meets the blindness criterion for a target the head was never trained on.

For MACE-MP-0, both scores also rank force and pressure errors better at high pressure:
- *u*<sub>lat</sub> versus force RMSE rises from 0.14 to 0.28;
- *V*<sub>seed</sub> versus |ΔP| rises from 0.02 to 0.43.

**Error decomposition (exploratory; Table S5).** Each signed test error is split into three additive parts:
- a pressure bias (the mean error at each pressure);
- a material offset (each material's mean error over its seven pressures, after removing the bias);
- a residual (the pressure- and structure-specific remainder).

The parts differ sharply between models.
- **MACE-MP-0:** 70% of the error variance is residual, 27% material offset and 3% pressure bias.
- **ORB-v3:** 57% material offset, 27% pressure bias and 16% residual.
- **MatterSim:** 62% material offset and 37% residual.

Within each pressure, MACE-MP-0's scores correlate mainly with the *signed* material offset: Spearman 0.25 [0.22, 0.28] for *u*<sub>lat</sub>, 0.33 [0.30, 0.36] for *V*<sub>seed</sub> and 0.24 [0.21, 0.27] for δ. They correlate only weakly with the magnitude of the residual (0.01–0.16). They therefore flag materials that MACE-MP-0 makes too high in energy at every pressure, rather than the pressure at which a given material fails.

ORB-v3's head correlates with no component (|ρ| ≤ 0.07). δ correlates weakly and negatively with ORB-v3's signed residual (−0.13 [−0.14, −0.12]): structures with more novel contacts are predicted slightly too soft, the same direction as ORB-v3's pressure bias.

**Table S5.** Error decomposition on the test split (exploratory). Left: share of error variance. Right: within-pressure Spearman correlation of each score with each component, averaged over pressures.

| Model | Score | Bias share | Offset share | Residual share | ρ(score, signed offset) | ρ(score, \|residual\|) |
|---|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | 0.03 | 0.27 | 0.70 | 0.25 [0.22, 0.28] | 0.16 [0.13, 0.18] |
| MACE-MP-0 | *V*<sub>seed</sub> | | | | 0.33 [0.30, 0.36] | 0.11 [0.08, 0.14] |
| MACE-MP-0 | δ | | | | 0.24 [0.21, 0.27] | 0.01 [−0.02, 0.03] |
| ORB-v3 | *u*<sub>conf</sub> (mean) | 0.27 | 0.57 | 0.16 | 0.00 [−0.03, 0.03] | 0.06 [0.04, 0.09] |
| ORB-v3 | δ | | | | −0.03 [−0.05, 0.01] | 0.10 [0.08, 0.12] |
| MatterSim v1 | – | 0.01 | 0.62 | 0.37 | – | – |

**What δ measures.** δ alone discriminates within pressure bins for MACE-MP-0 (AUROC 0.57–0.72, rising with pressure) but not for ORB-v3 (0.47–0.54).

It transfers to a third architecture without any fitting. For MatterSim, using MPtrj distances as a proxy reference, δ alone reaches a within-pressure AUROC of 0.58–0.64 (Fig. S2b). This is a label-free check on one model, not the planned transfer test R4.

The contrast suggests a mechanism: δ helps where the training data lack short contacts (MPtrj), and helps less for ORB-v3, whose OMat24 training frames include rattled and high-temperature configurations with short contacts.

![](figures/fig11_physics.png)
**Figure S2.** Physical interpretation on the test split (exploratory). (a) Spearman correlation of ORB-v3's confidence head with three error targets within each pressure bin. (b) Within-pressure AUROC of δ alone for F-abs for each model.



## S6.2 Imbalance-aware detection and DFT selection (exploratory)


Suppose a user recomputes with DFT the structures each score flags as most uncertain, separately at each pressure. The risk–coverage curves (Fig. S3) show how much that helps.

For MACE-MP-0, uncertainty is useful: recomputing the 30% most uncertain structures lowers the mean error of those kept as follows.

| Ranking | Error of structures kept (meV/atom) |
|---|---|
| Random choice | 556 |
| *u*<sub>lat</sub> | 229 |
| *C* | 220 |
| Oracle (true error) | 134 |

The gap in favour of *C* widens at larger budgets: 83 versus 124 meV/atom when 90% of structures are recomputed.

For ORB-v3, its confidence head is no better than random choice, while δ alone gives a modest reduction (78 versus 102 meV/atom at 90%).

Measured as DFT calls saved, the improvement from δ is small:
- to recover 80% of F-abs failures, *C* needs 74.9% of structures recomputed, against 75.4% for *u*<sub>lat</sub> and 80% at random;
- this difference of −0.5 percentage points [−0.8, −0.3] is statistically clear but practically minor;
- the main reason is that failures are the majority at high pressure, which bounds what any ranking can save.

**Class imbalance (exploratory; Table S6).** Because failures become the majority class, AUROC and PR-AUC for failures say little at high pressure. Failure prevalence rises from 34% to 96% for MACE-MP-0 and lies between 64% and 93% for ORB-v3. The average precision for failures (0.98 for MACE-MP-0 at 150 GPa) barely exceeds the prevalence. We therefore also report:
- **PR-AUC for the minority class**, i.e. finding the structures that are *reliable*, ranked by low uncertainty;
- **balanced accuracy** at an operating point fixed on the calibration split (the per-pressure threshold giving 80% failure recall there), then applied unchanged to test;
- **catastrophic errors**, |ΔE| > 250 and > 500 meV/atom, as a separate detection task.

The results separate the two models clearly:
- **MACE-MP-0.** Low uncertainty finds reliable structures at 2.5–3.0 times the chance rate at 150 GPa (average precision 0.10–0.13 against a prevalence of 0.04). *C* improves on the baseline at 100 GPa (+0.045 [+0.026, +0.064]) and, more weakly, at 150 GPa (+0.022 [+0.006, +0.040]). Balanced accuracy is modest (0.55–0.67 across pressures); at 100–150 GPa, specificity at 80% recall is only 0.38–0.55. Catastrophic errors are ranked well: average precision for |ΔE| > 500 meV/atom is 0.54 at 100 GPa against a prevalence of 0.27, and 0.70–0.72 at 150 GPa against 0.52.
- **ORB-v3.** Every score is at chance on every metric: balanced accuracy 0.48–0.53, and minority-class average precision equal to the success rate.

The DFT savings are bounded by the prevalence. When 96% of structures fail, even a perfect ranking must recompute 77% of them to catch 80% of failures; the scores need 78–79% [78, 79]. The savings are real only at low and intermediate pressure: 61% [59, 64] of structures for MACE-MP-0 at 0 GPa, against 80% at random.

**Table S6.** Imbalance-aware detection within pressure bins (test split; exploratory). AP = average precision; brackets give 95% grouped-bootstrap intervals.

| Model | Score | *P* (GPa) | Failure prevalence | AP, reliable class (chance) | Balanced accuracy | AP, \|ΔE\| > 500 meV/atom (prevalence) |
|---|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | 100 | 0.91 | 0.15 [0.13, 0.19] (0.09) | 0.59 [0.56, 0.61] | 0.54 [0.50, 0.58] (0.27) |
| MACE-MP-0 | *C* | 100 | 0.91 | 0.20 [0.17, 0.24] (0.09) | 0.64 [0.61, 0.66] | 0.56 [0.52, 0.60] (0.27) |
| MACE-MP-0 | *u*<sub>lat</sub> | 150 | 0.96 | 0.10 [0.08, 0.13] (0.04) | 0.67 [0.63, 0.71] | 0.70 [0.67, 0.72] (0.52) |
| MACE-MP-0 | *C* | 150 | 0.96 | 0.13 [0.09, 0.16] (0.04) | 0.66 [0.62, 0.70] | 0.72 [0.70, 0.75] (0.52) |
| ORB-v3 | *u*<sub>conf</sub> | 150 | 0.93 | 0.08 [0.07, 0.09] (0.07) | 0.53 [0.50, 0.56] | 0.03 [0.02, 0.05] (0.02) |
| ORB-v3 | *C* | 150 | 0.93 | 0.08 [0.07, 0.10] (0.07) | 0.53 [0.50, 0.55] | 0.04 [0.02, 0.06] (0.02) |

The practical value of uncertainty at high pressure is therefore *triage by error magnitude*, not detection of a rare failure class.

![](figures/fig10_risk_coverage.png)
**Figure S3.** Risk–coverage on the test split (exploratory): mean absolute error of the structures kept when the most uncertain structures in each pressure bin are recomputed with DFT, averaged over pressures. Oracle: ranking by the true error.



## S6.3 Phase-ranking case study (descriptive)


Polymorph pairs give a direct test of the decisions high-pressure users make. In total:
- 1,442 pair–pressure combinations come from 175 formulas, all three splits pooled;
- 789 remain after excluding pairs closer than 25 meV/atom (147 formulas).

The sample is too small to give a held-out test (protocol gate: at least 100 groups and 300 pairs per split), so the results are descriptive.

**Table S7.** Phase-ranking case study. Share of polymorph pairs whose stability order is predicted wrongly.

| Model | 0 GPa | 50 | 100 | 150 | AUROC of max(*u*<sub>A</sub>, *u*<sub>B</sub>) for a wrong ranking |
|---|---|---|---|---|---|
| MACE-MP-0 | 21% | 28% | 34% | 36% | 0.64 |
| ORB-v3 | 3% | 7% | 7% | 12% | 0.66 |
| MatterSim v1 | 9% | 9% | 7% | 11% | – |

Ranking errors rise with pressure for MACE-MP-0 and ORB-v3. MatterSim, which saw high-pressure data in training, stays at 6–11%.

The larger per-structure uncertainty of the two polymorphs flags wrong rankings modestly. δ does not flag them (AUROC 0.39–0.55). This is consistent with δ detecting *absolute* novelty, which largely cancels in the difference between two polymorphs at the same pressure.



# S7. Bootstrap and permutation details

**Table S8.** Resampling settings. All bootstraps resample chemical systems with replacement (all structures of a sampled system are included); intervals are percentile intervals.

| Analysis | Resamples | Seed | Statistic |
|---|---|---|---|
| Blindness gate, *B*(150) − *B*(0) | 2,000 | protocol v6 | difference of Spearman correlations |
| R2 ΔAUROC | 2,000, paired | protocol v6 | pooled AUROC difference, Holm across models |
| S5 robustness grid | same 2,000 resamples per setting | protocol v6 | ΔAUROC |
| Coverage intervals | 1,000 | 0 | coverage per pressure |
| Chemistry baseline (E001) | 300 | 3 | mean *B*, incremental AUROC |
| Paired lookup − uncertainty | 300 | 12 | difference of mean *B* |
| Rank-average increment (E006) | 300 | 6 | AUROC difference |
| Cross-model deviation (E003) | 300 | 4 | mean *B*, AUROC |
| Transfer test (E004) | 300 | 5 | coverage and interval score at unseen pressures |
| Selection audit (E007) | 200 | 7 | frequency of selected score |
| Second reference (E005) | 200 | 11 | mean *B* |

**Permutation tests.** NC1 (pre-registered) shuffles δ<sub>max</sub> within pressure × chemical-system groups; in the test split 89% of these groups are singletons and hold 78% of structures, so for most structures the permutation is the identity. The pressure-only permutation (exploratory) shuffles δ<sub>max</sub> within each pressure bin; both use frozen detector coefficients and 1,000 permutations, with *p* = (1 + #{permuted ≥ observed})/(1 + 1,000).

# S8. Additional calibration analyses

**Chemical-system-level rules (secondary/exploratory).**

**Dependence between structures.** Treating chemical systems rather than structures as the exchangeable unit does not change this picture.
- With per-pressure calibration, the group-weighted and group-level rules give 0.89–0.91 for *C* at every pressure for both models.
- The group-level rule pooled over pressures avoids under-coverage (0.95 at 150 GPa) only by over-covering elsewhere (0.97–0.99), with intervals almost twice as wide at 0 GPa (86 versus 47 meV/atom for MACE-MP-0). It protects whole chemical systems, not a given pressure.
- Coverage varies between chemical systems: with per-pressure calibration, 80–83% of systems with at least seven test structures reach a coverage of 0.8 or more.

The calibration error of *C* (ENCE 0.13–0.24 for MACE-MP-0) is at or below that of the baseline (0.18–0.29) at every pressure.



**ENCE.** The calibration error of *C* (ENCE 0.13–0.24 for MACE-MP-0) is at or below that of the baseline (0.18–0.29) at every pressure.

**Selection audit (exploratory).** Table S9 shows that the score chosen on validation is the one the calibration split chooses too, so the validation labels did not drive the choice.

**Table S9.** Baseline-score selection by AUROC (F-abs) on calibration and validation, and cross-fitted coverage on test.

| Model | Candidate | AUROC, calibration | AUROC, validation | Selected in bootstrap resamples | Cross-fitted Mondrian coverage (test, per pressure) |
|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | 0.824 | 0.820 | 100% | 0.884–0.908 |
| MACE-MP-0 | *V*<sub>seed</sub> | 0.761 | 0.750 | 0% | – |
| ORB-v3 | *u*<sub>conf</sub> (mean) | 0.576 | 0.591 | 100% | 0.885–0.931 |
| ORB-v3 | *u*<sub>conf</sub> (max) | 0.568 | 0.584 | 0% | – |

**Superseded analysis.**


An earlier version of Section 5.6 fitted the scale *s*(*u*) and took the conformal quantile on the same calibration split on which *C* had been fitted. This gives no finite-sample guarantee, and it was replaced by the three-split procedure of Section 4. The superseded numbers were nearly identical:
- pooled calibration at 150 GPa: 0.84 (baseline) and 0.85 (*C*) for MACE-MP-0, and 0.79 and 0.82 for ORB-v3;
- per-pressure calibration: 0.89–0.92 for both models.

They are kept in the result files (`calibration_test.json`) for transparency.



# S9. Robustness and sensitivity analyses


**δ settings (S5, secondary).** Table S10 summarises the 108-setting grid. The primary setting is a 1st-percentile contact distance, a 6 Å radius, 50 reference samples and a fallback factor of 0.9.

- **MACE-MP-0: robust.** ΔAUROC is positive and its 95% CI excludes zero in all 108 settings (ΔAUROC +0.006 to +0.012; the lowest CI bound is +0.0035). The gain shrinks slightly at the 5th percentile and at larger radii, but never changes sign.
- **ORB-v3: not robust.** The sign and significance hold in 72 of 108 settings (67%), below the pre-registered 80% bar. ΔAUROC ranges from −0.006 to +0.024. The failures depend on one parameter, the percentile defining the short-contact reference *q*<sub>ab</sub>. At the 0.5th and 1st percentiles every setting agrees with the primary result; at the 2nd percentile the 7 Å radius cells fail; at the 5th percentile no setting retains a gain (ΔAUROC −0.006 to 0.000). The radius, minimum sample count and fallback factor barely matter.

**Table S10.** S5 sensitivity of the detector gain over 108 δ settings (secondary; test split). Share of settings in which ΔAUROC keeps its sign and significance.

| Model | All settings | *q* = 0.5% | 1% | 2% | 5% | ΔAUROC range | Verdict |
|---|---|---|---|---|---|---|---|
| MACE-MP-0 | 108/108 (100%) | 100% | 100% | 100% | 100% | +0.006 to +0.012 | Robust |
| ORB-v3 | 72/108 (67%) | 100% | 100% | 67% | 0% | −0.006 to +0.024 | Not robust |

This agrees with the permutation control: the ORB-v3 gain is fragile as well as non-specific to compression, while the small MACE-MP-0 gain is stable.

**Training-data overlap (secondary).** OMat24 records the Alexandria source of every frame. We checked the benchmark materials against those sources:
- 250 of our 9,155 materials (2.7%) are sources in the OMat24 validation subsets used for the ORB-v3 distance reference;
- in the official one-million-frame sample of the OMat24 *training* set (about 1% of it), 1,263 materials (13.8%) appear as sources. This is a lower bound, and the true overlap is likely much larger.

Whether a sampled training frame duplicates a benchmark structure depends on pressure. StructureMatcher, without volume rescaling, finds a match:
- for 52% of the overlapping materials at 0 GPa;
- for only 11% at 150 GPa.

Overlap therefore concerns mainly the low-pressure end of the benchmark.

Excluding the 1,469 materials found in either source changes no ORB-v3 result (Table S11). Overlapping materials have only 3–7 meV/atom lower error than the rest. ORB-v3's results are thus not independent of its training data, but they are not driven by it.

**Table S11.** ORB-v3 results with and without the materials found in OMat24 (test split; gate on calibration).

| | All materials | Overlap excluded |
|---|---|---|
| Structures (test) | 25,480 | 21,252 |
| *B*(150 GPa), gate | −0.095 | −0.085 |
| ΔAUROC (R2) | +0.018 [+0.012, +0.023] | +0.018 [+0.012, +0.024] |
| Energy MAE at 150 GPa (meV/atom) | 182 | 182 (seen materials: 180) |



**Failure threshold.**

**Threshold sweep (secondary).** At 150 GPa, 96% of MACE-MP-0 structures exceed the 25 meV/atom threshold, so F-abs becomes nearly uninformative at high pressure. Sweeping the threshold from 5 to 500 meV/atom (above 100 is exploratory) gives a consistent picture:
- **MACE-MP-0:** *C* exceeds the baseline within pressure bins at almost every threshold, by up to 0.06 at 100–150 GPa. At 100 meV/atom, within-pressure AUROC is 0.69–0.87 for *C* and 0.66–0.86 for the baseline.
- **ORB-v3:** the baseline stays near chance at every threshold up to 100 meV/atom. *C* reaches 0.67–0.71 only for rare catastrophic errors above 500 meV/atom (1–2% of structures).



**Second DFT reference.** Details of the WBM-MatPES analysis are given with its results in main-text Section 4.7 and in `research/results/E005_wbm_matpes.json`.

# S10. Failed and negative experiments

All of the following are reported as results; none was removed.

**Table S12.** Hypotheses and analyses that failed or were inconclusive.

| Item | Category | Outcome |
|---|---|---|
| Pressure blindness of uncertainty | confirmatory | Not supported (no score lost ranking ability) |
| Shared cross-model error rising with pressure (R1) | confirmatory | Not supported; metric shown to be scale-insensitive (below) |
| Compression-specific ORB-v3 detection gain | confirmatory + controls | Gain significant but ≈ 75% pressure tracking; robust in only 67% of settings |
| ORB-v3 confidence head for energy errors | secondary | At chance at every pressure |
| NC1 permutation control | confirmatory safeguard | Underpowered (singleton groups) |
| Uncertainty beyond chemistry (MACE-MP-0) | exploratory | Small (+0.014 AUROC); lookup ranks errors better |
| Reliability declining with degree of shift within pressure | exploratory | Not supported (AUROC 0.63/0.59/0.65 by δ tercile) |
| Calibration transfer for ORB-v3 | pre-registered exploratory | Coverage criterion not met (0.825 < 0.85) |
| δ flagging wrong phase rankings | descriptive | No (AUROC 0.39–0.55) |
| DFT savings at high pressure | exploratory | Negligible when > 90% of structures fail |
| Transfer test to held-out architectures (R4); negative controls NC2–NC5 | planned in v6 | Not performed |
| CHGNet evaluation | planned | Feasibility only |

**Shared error (R1) in full.**


**Confirmatory result.** On the test split, the pre-registered shared fraction *S*<sub>b</sub> does not rise with pressure (Table S13), so R1 is not supported.
- For the disjoint-data pair (MACE-MP-0, ORB-v3), the trend is −0.32 [−0.39, 0.00].
- For the pair sharing MPtrj (MACE-MP-0, MatterSim), *S*<sub>b</sub> falls monotonically to 0.50.

**Table S13.** Shared fraction *S*<sub>b</sub> on the test split, primary label (confirmatory). Independent errors give 0.5.

| Pair | Training data | 0 GPa | 50 | 100 | 150 | Trend [95% CI] |
|---|---|---|---|---|---|---|
| MACE-MP-0 / ORB-v3 | disjoint | 0.53 | 0.46 | 0.46 | 0.50 | −0.32 [−0.39, 0.00] |
| MACE-MP-0 / MatterSim | shared | 0.60 | 0.53 | 0.51 | 0.50 | −1.00 [−1.00, −0.89] |

![](figures/fig6_r1_test.png)
**Figure S4.** Shared error on the test split. (a) Pre-registered shared fraction *S*<sub>b</sub> (confirmatory). (b) Within-pressure rank correlation of signed errors (exploratory).

**Limitation of the metric.** *S*<sub>b</sub> is not normalised for unequal error scales, a limitation that only became clear after the test. Above 100 GPa, MACE-MP-0's error variance is 45 to 3,270 times that of the other models, which pushes *S*<sub>b</sub> towards 0.5 regardless of how the errors relate.

**Scale-free versions (exploratory; Fig. S5).** These give a more nuanced picture.
- **MACE-MP-0 / ORB-v3 (disjoint data).** The errors become *anti*-correlated under compression (Pearson ρ = −0.26 at 100 GPa) and return to zero at 150 GPa. There is no rising trend on any measure.
- **MACE-MP-0 / MatterSim (share MPtrj).** The correlation is largest at 0 GPa (ρ = 0.32) and falls to about 0.07 under compression.
- **ORB-v3 / MatterSim (both trained on Alexandria-derived data).** This pair was not pre-registered for R1. Its correlation rises from 0.01 to 0.19, with trend +0.89 [+0.21, +0.96] on standardised errors. The rise is not significant on the rank-based or robust versions (trends +0.21 [−0.57, +0.79] and +0.86 [−0.14, +0.96]).

**Validation of the metrics (exploratory; Table S14).** For two error series with correlation ρ and variance ratio *r*, *S*<sub>b</sub> = (1 + *r* + 2ρ√*r*) / (2(1 + *r*)), which tends to 0.5 for *any* ρ as *r* grows. A simulation at the test sample size (3,640 per bin, 200 replicates) with *r* = 1, 45 and 3,270 (the observed range) confirms this:
- at *r* = 3,270, a strong shared component (ρ = 0.8) gives *S*<sub>b</sub> = 0.51, indistinguishable from independence;
- 2*S*<sub>z</sub> − 1 and the robust version recover ρ to within 0.01 for Gaussian errors and 0.02 for heavy-tailed (*t*<sub>3</sub>) errors;
- Spearman ρ is slightly low under heavy tails (0.76 for a true 0.8).

The pre-registered *S*<sub>b</sub> therefore could not have detected shared error at high pressure even if it existed. The scale-free results are the informative ones, but they remain exploratory; a confirmatory test would need a new protocol.

**Table S14.** Simulation of shared-error metrics with known correlation ρ and unequal error scales (exploratory; mean of 200 replicates).

| Errors | True ρ | Variance ratio | *S*<sub>b</sub> | ρ from *S*<sub>z</sub> | Spearman | ρ, robust |
|---|---|---|---|---|---|---|
| Gaussian | 0.5 | 1 | 0.750 | 0.501 | 0.484 | 0.501 |
| Gaussian | 0.5 | 3,270 | 0.509 | 0.501 | 0.483 | 0.501 |
| Gaussian | 0.8 | 1 | 0.900 | 0.800 | 0.786 | 0.800 |
| Gaussian | 0.8 | 45 | 0.617 | 0.800 | 0.786 | 0.800 |
| Gaussian | 0.8 | 3,270 | 0.514 | 0.800 | 0.785 | 0.800 |
| *t*<sub>3</sub> | 0.8 | 3,270 | 0.514 | 0.799 | 0.758 | 0.788 |

The protocol listed in advance what such a pattern would mean: shared bias limited to models with related training data points to the data, not the physics. The evidence here is weak, and shared errors are not ruled out: even the largest correlation explains under 4% of the error variance.

![](figures/fig8_r1_scalefree.png)
**Figure S5.** Scale-free shared error on the test split (exploratory): Pearson correlation of signed errors within each pressure bin for each model pair, with 95% grouped-bootstrap bands.



# S11. Reproducibility and computational details

- **Compute.** A laptop CPU (Intel i5-8259U, 8 GB RAM) and free Kaggle T4 GPUs; no paid compute. MACE-MP-0 single points take about 0.2 s per structure on the CPU; the WBM-MatPES run of 18,980 structures, including δ and latent scores, took about 2.5 h.
- **Failed runs.** All 64,085 benchmark structures and all 18,980 WBM-MatPES structures were evaluated without failed predictions; no structure was excluded.
- **Repository contents.** Code (`pbu/`), protocols and tags, `freeze.json`, the run registry (`registry/runs.jsonl`, one line per run with code version, checkpoint, split hash and hardware), the experiment registry, per-structure predictions and scores (`results/stage2/*.parquet`, `research/results/wbm/`), result files, figure and manuscript scripts, dependency locks (`research/requirements_lock_*.txt`) and `REPRODUCE.md` with the command for every table and figure.
- **Tests.** 23 unit tests (`tests/`) cover stress units and sign conventions, enthalpy–energy conversion, δ and its fallback, AUROC and Holm correction, conformal quantiles (structure, weighted and group level), the shared-error metrics and simulation, the error decomposition, and the code locks that keep the test split closed until baselines are frozen.
- **Availability.** The repository has not yet been made public; the link will be added to the next version.


# S12. Information content and incremental value (exploratory)

Reproduced from `research/STEP4_RESULTS.md`.

Plan: `research/protocols/plan-step4-information-content.md` (commit f7619c2, written before any step-4 output).
Code: `pbu/step4_info.py` (8dfd415), `pbu/step4_f1only.py` (94b4da2, post-hoc correction, committed before running).
Outputs: `research/results/STEP4_information_content.json`, `research/results/STEP4_f1only.json`; logs in `research/logs/STEP4*.log`.
Status: **exploratory** (Alexandria test split, reused; no multiplicity correction). Bootstrap: 1,000 resamples grouped by chemical system, seed 20261219. Intervals for fitted models are conditional on the fitted maps.

Strata (test split): All n = 25,480 (3,193 chemsys after filtering); non-lanthanide N n = 11,543 (1,416); lanthanide L n = 13,937 (1,777). Incremental analyses use 25–150 GPa (strain undefined at 0 GPa).

## S12 · A. How much of u is composition? (R² of u on element indicators, strain, both; within pressure)

| Model | Stratum | 25 GPa elements / strain / both | 150 GPa elements / strain / both |
|---|---|---|---|
| MACE-MP-0 | All | 0.49 / 0.00 / 0.51 | 0.55 / 0.16 / 0.66 |
| MACE-MP-0 | N | 0.53 / 0.03 / 0.55 | 0.50 / 0.03 / 0.59 |
| MACE-MP-0 | L | 0.50 / 0.16 / 0.57 | 0.52 / 0.47 / 0.70 |
| ORB-v3 | All | — | 0.46 / 0.21 / 0.59 |

About half of the variance of u_lat is explained by which elements are present; in lanthanide compounds at high pressure strain explains another large share.

## S12 · B–C. What does u rank? (MACE-MP-0, within-pressure Spearman)

- **Against different labels at 150 GPa (All):** |ΔE| 0.49; per-element offset-corrected error 0.48; |material offset| 0.12; pressure-specific residual 0.04 (0.04–0.27 across pressures). *Corrected after the v8 audit: an earlier version mislabelled the material offset as a per-element offset; u does not merely encode element identity (see main text §4.3 and the erratum in research/STEP4_RESULTS.md).*
- **Partial correlation with |ΔE| at 150 GPa:** raw 0.49 → given lookup 0.36 → given strain + pressure mismatch 0.11 → given both 0.09. In N: 0.30 → 0.06 (given LF); in L: 0.56 → 0.11.
- **Tail recall (top 10% of u within each pressure, 25–150 GPa):** errors > 1 eV/atom (2,527 events): u 0.32, strain 0.21, lookup 0.32. **Errors > 10 eV/atom (185 events): u 0.96, strain 0.51, lookup 0.89.** None of the 185 has u = +∞; they concentrate in Y and lanthanide compounds (Y 66, Pr 53, Nd 52, Sm 47, La 43). ORB-v3 has no error > 10 eV/atom.

## S12 · D–E. Incremental value (fit on calibration, evaluate on test; mean within-pressure Spearman gain, AUROC gain for F-abs)

### D-1 Pre-specified feature set (strain + pressure mismatch) — see deviation D4.1

| Model | Stratum | u beyond LF | LF beyond u | labels beyond LF+u |
|---|---|---|---|---|
| MACE-MP-0 | All | +0.007 [0.004, 0.010] | +0.329 [0.309, 0.353] | +0.011 [0.008, 0.014] |
| MACE-MP-0 | N | +0.024 [0.016, 0.030] | +0.403 [0.365, 0.444] | +0.006 [0.002, 0.010] |
| MACE-MP-0 | L | +0.002 [−0.000, 0.004] | +0.311 [0.284, 0.338] | +0.010 [0.006, 0.013] |
| ORB-v3 | All | −0.006 [−0.009, −0.003] | +0.372 [0.353, 0.393] | +0.185 [0.172, 0.199] |
| ORB-v3 | N | +0.007 [0.003, 0.010] | +0.301 [0.259, 0.343] | +0.176 [0.158, 0.194] |
| ORB-v3 | L | +0.002 [−0.007, 0.011] | +0.380 [0.348, 0.409] | +0.159 [0.142, 0.177] |

### D-2 Practically label-free set (strain only) — the basis for conclusions

| Model | Stratum | Model Spearman: u / strain / strain+u / +lookup | u beyond strain | strain beyond u | lookup beyond strain+u |
|---|---|---|---|---|---|
| MACE-MP-0 | All | 0.378 / 0.479 / 0.525 / 0.572 | +0.046 [0.036, 0.055]; AUROC +0.013 | +0.146 [0.129, 0.165] | +0.048 [0.040, 0.057] |
| MACE-MP-0 | N | 0.257 / 0.480 / 0.531 / 0.557 | **+0.050 [0.036, 0.065]**; AUROC +0.019 | +0.273 [0.236, 0.311] | +0.026 [0.017, 0.036] |
| MACE-MP-0 | L | 0.429 / 0.479 / 0.503 / 0.555 | +0.024 [0.014, 0.034]; AUROC +0.006 [−0.002, 0.014] | +0.074 [0.058, 0.091] | +0.052 [0.041, 0.064] |
| ORB-v3 | All | 0.030 / 0.211 / 0.233 / 0.530 | +0.022 [0.013, 0.031] | +0.203 [0.179, 0.227] | +0.298 [0.276, 0.319] |
| ORB-v3 | N | 0.057 / 0.129 / 0.135 / 0.447 | +0.007 [0.001, 0.012] | +0.078 [0.036, 0.122] | +0.311 [0.277, 0.342] |
| ORB-v3 | L | 0.079 / 0.284 / 0.356 / 0.584 | +0.071 [0.055, 0.089]; AUROC +0.049 | +0.277 [0.238, 0.310] | +0.228 [0.202, 0.255] |

Excluding structures with |ΔE| > 10 eV/atom leaves the MACE-MP-0 increments of u unchanged to three decimals (LF beyond u rises by ≤ 0.015). ORB-v3 has no such errors, so its numbers are unaffected.

## S12 · F. Outlier robustness of the E004 interval scores (unseen pressures 125–150 GPa, test)

| Model | Scale | Coverage | Mean IS (meV) | Median IS | Mean IS excl. >10 eV |
|---|---|---|---|---|---|
| MACE-MP-0 | constant | 0.485 | 12,914 | 638 | 6,176 |
| MACE-MP-0 | pooled u (iso_u) | 0.744 | 9,563 | 1,069 | 3,429 |
| MACE-MP-0 | nearest bin | 0.817 | 9,010 | 1,369 | 3,101 |
| MACE-MP-0 | pressure-linear | 0.904 | 10,170 | 3,663 | 3,966 |
| MACE-MP-0 | **pre-registered (dev + u)** | **0.921** | **3,808** | 1,053 | 1,668 |
| ORB-v3 | constant | 0.574 | 647 | 163 | 647 |
| ORB-v3 | nearest bin | 0.830 | 471 | 305 | 471 |
| ORB-v3 | **pre-registered (dev)** | 0.825 | **461** | 294 | 461 |

The E004 ranking by mean IS survives removing > 10 eV/atom errors for MACE-MP-0 (pre-registered 1,668 vs best alternative 3,101). Medians favour narrow, under-covering intervals (constant), so the median IS is not a stand-alone criterion. The pre-registered MACE-MP-0 scale uses cross-model deviation, which is partly a reference-accuracy proxy (v7 §4.8) — its interval advantage is real for this reference but not evidence about uncertainty.

## S12 · Summary (what u captures, what it misses)

1. **Captures:** composition (≈ 50% of its variance), compression in lanthanide compounds, and catastrophic failures (96% recall of > 10 eV/atom errors in the top decile).
2. **Misses:** much of the pressure-specific residual error (Spearman 0.04–0.27 across pressures; see main text §4.3).
3. **Adds beyond strain:** +0.05 Spearman (N, at threshold), +0.02 (L), below the pre-set meaningful level in the pooled set. Strain adds +0.07 to +0.27 beyond u.
4. **ORB-v3 head:** no stand-alone information; small conditional value in lanthanides (+0.07), unexplained.
5. **Labels beyond strain + u:** +0.03 to +0.05 (MACE-MP-0), +0.23 to +0.31 (ORB-v3).

## S12 · Deviations from the step-4 plan (`research/protocols/plan-step4-information-content.md`, commit f7619c2)

| # | Deviation | When identified | Effect |
|---|---|---|---|
| D4.0 | Implementation decisions, fixed in code before any step-4 output existed (commit 8dfd415): strain is undefined at 0 GPa, so incremental summaries cover 25–150 GPa; models are fitted within stratum; the lookup used as a training input is cross-fitted over 5 chemsys folds | Before running | Clarification; no outcome had been seen |
| D4.1 | **The pressure-mismatch feature F2 = \|P_model − P_target\| is not label-free in substance.** At the DFT-relaxed geometry the DFT pressure equals the target to within ≈ 0.5 GPa (median P_dft 0.2–0.4 GPa above target), so F2 ≈ \|P_model − P_DFT\|. That is the model's stress error, a label (the plan's L6). After a model relaxation F2 is zero by construction. The plan listed F2 as label-free; that classification was wrong. **Added (post hoc):** a strain-only incremental test (M_F1, M_F1+u, M_F1+u+LK), committed before it was run (94b4da2) | During the main run. The problem was recognised from the definition and the P_pred/P_dft medians, before the strain-only results existed. The main-run MACE increments (with F2) had been seen. | Conclusions about label-free value rest on the strain-only test. The F1 + F2 results are reported as "physics plus a stress-error proxy" |
| D4.2 | The plan's repeat of D–E on MatPES labels is infeasible: E005/E010 stored no predicted stress (no F2), and WBM-MatPES has no 0 GPa geometry (no F1). E010's pre-specified S2 (strain from 25 GPa vs u on MatPES labels) stands in | Before running (in code docstring) | Narrower reference-robustness evidence for incremental value |
| D4.3 | The E004 robust interval scores use the tagged E004 functions, imported unchanged (`git diff protocol-v7-E004 -- pbu/e004_extrap.py` empty) | — | None |


# S13. Second DFT reference: pre-registered replication E010

Reproduced from `research/E007_RESULTS.md`; protocol `research/protocols/protocol-E007.md` (tag `protocol-E007`).

**Study type:** prospective, hypothesis-informed replication. It is **not** an independent confirmation and **not** confirmatory: the materials are Alexandria calibration materials that were already seen (`research/E007_DATASET_INDEPENDENCE_AUDIT.md`).

## S13 · Execution record

| Item | Value |
|---|---|
| Frozen protocol | `research/protocols/protocol-E007.md`, commit **`525f6618216ed7ff91c90ae8fd6b09ad0a399a24`**, annotated tag `protocol-E007` (2026-12-17 13:39:07 +0545) |
| Run start | 13:39:10 +0545 (3 s after the tag), code unchanged from tag |
| Run end | ≈ 16:00 +0545. 19,239 structures, **0 failures**, ≈ 2.3 h CPU (log: 19,000 at 8,147 s) |
| Raw outputs sealed before analysis | `research/archive/E010_raw/` (read-only, `SHA256SUMS`), commit e661ad1. `e010_mace.parquet` SHA-256 `c8a15c297502681214014aaad377d4c51d8ffcfc658bdbd7f2776e95f00549fc` |
| Analysis | Single run of the frozen code (`git diff protocol-E007 -- pbu/e010_confirm.py` empty). Output `research/results/E010_confirmation.json`, log `research/logs/E010_analysis.log`, committed unedited (0fc2990) |
| Independent re-computation | `research/e010/independent_check.py` (committed before outcomes, feeeaa8) → `research/results/E010_independent_check.json`. **All five primary point estimates and both trends agree to ≥ 4 decimals** |
| Software | Python 3.11.15; torch 2.2.2; mace-torch 0.3.12; numpy 1.26.4; scipy 1.17.1; pandas 3.0.6; pymatgen 2026.10.24; ase 3.30.0; scikit-learn 1.9.1; macOS 15.8.1 x86_64 |
| Checkpoint | `20231203mace128L1_epoch199model`, SHA-256 `01bfe221…5845`. Latent reference `results/latent/mace_ref.npz` SHA-256 `9a6b0fa7…921a` |
| Seeds | 20261217 (primary bootstrap), 20261218 (secondary); 2,000 grouped resamples each |
| Deviations | None in execution or analysis (`research/E007_PROTOCOL_DEVIATIONS.md`) |

## S13 · Sample sizes and precision by stratum

| Stratum | Structures | Materials | Chemical systems | Per-pressure cells (25 … 150 GPa) | u = +∞ |
|---|---|---|---|---|---|
| N (no lanthanide) | 9,253 | 1,578 | 1,354 | 1,574 / 1,549 / 1,564 / 1,567 / 1,567 / 1,432 | 304 |
| L (lanthanide) | 9,986 | 1,858 | 1,686 | 1,720 / 1,633 / 1,638 / 1,715 / 1,719 / 1,561 | 37 |
| A (all) | 19,239 | 3,436 | 3,040 | — | 341 |

- **Cell minimum.** No cell is below the 300-structure minimum.
- **Precision of the strata.** The two strata are similar in size. Their intervals differ in width: H1-N 0.15 vs H1-L 0.10 (95% width). Some of this comes from the N stratum's lower and noisier correlations.

## S13 · The five primary decisions (fixed order)

Decision bounds are one-sided at α = 0.01 each (Bonferroni over five). Effect sizes come with 95% intervals.

| ID | Statistic | Effect size [95% CI] | Decision bounds [1%, 99%] | Verdict (frozen code, verbatim) | Meaning per protocol §5 |
|---|---|---|---|---|---|
| **H1-N** | Δ_N = B(150) − B(25), u, non-lanthanide; trend T_N | **+0.253 [+0.177, +0.328]**; T_N = +1.00 | [+0.165, +0.340] | `positive_established` | **Rise established**: blindness *not* replicated |
| **H1-L** | Δ_L, lanthanide; trend T_L | **+0.312 [+0.262, +0.362]**; T_L = +1.00 | [+0.255, +0.371] | `positive_established` | Rise established |
| **H3** | Δ_L − Δ_N | **+0.059 [−0.032, +0.147]** | [−0.048, +0.165] | `inconclusive` | Not established that the rise is larger with lanthanides |
| **H2-N** | G_N = mean_P [B(lookup) − B(u)], non-lanthanide | **+0.269 [+0.217, +0.318]** | [+0.204, +0.326] | `positive_established` | Lookup ranks errors better than u |
| **H2-L** | G_L, lanthanide | **−0.169 [−0.207, −0.134]** | [−0.215, −0.128] | `negative_established` | **u ranks errors better than the lookup** |

**Underlying B(P)** (Spearman of score with |ΔH|/atom against MatPES labels; 25, 50, 75, 100, 125, 150 GPa):

| | N | L |
|---|---|---|
| u (latent distance) | −0.07, 0.03, 0.07, 0.11, 0.16, 0.18 | 0.31, 0.42, 0.50, 0.59, 0.61, 0.63 |
| Lookup (fitted on the Alexandria test split) | 0.06, 0.24, 0.35, 0.45, 0.50, 0.49 | −0.09, 0.24, 0.45, 0.53, 0.47, 0.43 |

**Effect-size reading (commitment 11).**
- H1-N is a moderate rise from a very low level. Non-lanthanide u never exceeds B = 0.18, which is weak ranking even at 150 GPa.
- H1-L is a rise from a moderate to a fairly strong level.
- The H3 point estimate (+0.06) is small, and its interval includes 0.
- Both H2 effects are large (|G| ≈ 0.17–0.27), in opposite directions.

## S13 · Secondary analyses (pre-specified; 95% intervals; not decisions)

| ID | Quantity | N | L | A |
|---|---|---|---|---|
| S1 | u vs pressure-differenced label \|e(P) − e(25)\|: B(50 → 150) | 0.06 → 0.20; Δ +0.14 [+0.09, +0.20] | 0.49 → 0.59; Δ +0.10 [+0.06, +0.14] | 0.34 → 0.47; Δ +0.13 [+0.10, +0.16] |
| S2 | Label-free strain25: B(50 → 150) | 0.27 → 0.58 | 0.31 → 0.47 | 0.38 → 0.57 |
| S2 | Mean B(strain25) − B(u), P ≥ 50 | **+0.36 [+0.31, +0.41]** | **−0.13 [−0.17, −0.10]** | +0.05 [+0.02, +0.08] |
| S3 | V_seed B(25 → 150) | 0.09 → 0.24 | 0.31 → 0.60 | 0.26 → 0.53 |
| S4 | H1 rule, all structures | — | — | Δ +0.30 [+0.26, +0.33], T = +1.00 (rise) |
| S5 | Excluding e > 10 eV/atom (367 structures) | Δ_u +0.24, T +1.00, G +0.27 | Δ_u +0.20, T +0.77, G −0.18 | — |
| S6 | Signed-error agreement MatPES vs Alexandria, same materials (25 → 150 GPa) | 0.69, 0.82, 0.91, 0.94, 0.96, 0.97 | **0.15, 0.31, 0.49, 0.65, 0.74, 0.80** | — |

**Context: MACE error size against MatPES labels (MAE / median, meV/atom).**

| Stratum | 25 GPa | 150 GPa |
|---|---|---|
| N | 114 / 79 | 1,010 / 315 |
| L | 762 / 544 | 7,131 / 1,861 |

The lanthanide errors against MatPES are far larger than against Alexandria. That is consistent with the references disagreeing for lanthanides (S6), not with a property of the model alone.

## S13 · Reference-specific classification (commitment 13)

| Finding | Class | Reason |
|---|---|---|
| H1-N (non-lanthanide rise) | **(a), with a caveat at low pressure** | The references agree well for non-lanthanide structures from 75 GPa up (S6 ≥ 0.91), so the rise mainly reflects model-uncertainty behaviour. At 25 GPa agreement is 0.69, and B(25) = −0.07 differs from Alexandria's +0.26 for the *same materials*. Part of Δ_N comes from a reference-dependent starting point. |
| H1-L (lanthanide rise) | **(c) not separable** | Inter-reference agreement for lanthanides is 0.15–0.80, and MatPES-label errors are about 7× the Alexandria ones. u could be ranking model error, reference offsets that correlate with element identity, or both. |
| H3 | (c) | It is built on H1-L. |
| H2-N (lookup > u) | **(a)** | The lookup was fitted on the Alexandria test split, different materials. The references agree for non-lanthanide structures. |
| H2-L (u > lookup) | **(b)/(c)** | The lookup carries *Alexandria-specific* per-element error levels. For lanthanides those differ strongly from MatPES (S6), so the lookup is transferred across references where the references disagree. This is evidence of reference disagreement as much as of u's skill. |
| S2-N (strain ≫ u) | (a) | As for H2-N. |

## S13 · Summary

**All five primary decisions:**

| ID | Hypothesis | Verdict | Effect size [95% CI] |
|---|---|---|---|
| H1-N | Non-lanthanide blindness | **Not replicated**; rise established | +0.25 [+0.18, +0.33] |
| H1-L | Lanthanide blindness | Rise established | +0.31 [+0.26, +0.36] |
| H3 | Larger rise with lanthanides | Inconclusive | +0.06 [−0.03, +0.15] |
| H2-N | Lookup better than u (non-lanthanide) | Lookup better | +0.27 [+0.22, +0.32] |
| H2-L | Lookup better than u (lanthanide) | u better | −0.17 [−0.21, −0.13] |

Interpretation follows the frozen rules (protocol §10) in `research/E007_CLAIM_ASSESSMENT.md`.


# S14. Analyses added after the v8 review

The v8 review and the v9 audit and re-audit were performed by separate instances of an AI assistant, not by human reviewers (see the main text, *Use of AI tools*).

## S14.1 E011: strain from MACE-MP-0's own relaxations (pre-registered exploratory)

Protocol `research/protocols/protocol-E011.md` (tag `protocol-E011`); code `pbu/e011_model_strain.py`; raw outputs `research/results/e011/` (committed before the single analysis run); result `research/results/E011_model_strain.json`.

| Class | Materials | B(S_m) 50/100/150 | B(S_DFT) 50/100/150 | B(u) 50/100/150 | G = B(S_m) − B(u) [95% CI] | Verdict | S_DFT − S_m [95% CI] | ρ(S_m,S_DFT) 50/100/150 | Converged rows | S_m > 0.6 rows (mean \|ΔE\|, meV) |
|---|---|---|---|---|---|---|---|---|---|---|
| non-lanthanide | 120 | 0.40 / 0.54 / 0.45 | 0.45 / 0.59 / 0.59 | 0.17 / 0.20 / 0.33 | +0.230 [+0.062, +0.390] | model strain better | 0.078 [0.042, 0.118] | 0.97 / 0.96 / 0.90 | 0.88 | 58 (865) |
| lanthanide | 120 | 0.42 / 0.32 / 0.24 | 0.48 / 0.64 / 0.61 | 0.43 / 0.53 / 0.55 | -0.173 [-0.305, -0.040] | u better | 0.247 [0.181, 0.317] | 0.93 / 0.84 / 0.77 | 0.95 | 22 (2157) |

S4 (converged only): G = +0.285 (N), -0.113 (L). S5 (rank-average minus better single score) per pressure: N +0.018, -0.035, +0.023; L +0.059, -0.055, -0.130.

## S14.2 Nonlinear sensitivity of incremental value (post hoc)

Gradient-boosted trees replace linear/logistic models in the strain-only test (`pbu/step4_nonlinear.py`).

| Stratum | u beyond strain | strain beyond u | lookup beyond strain + u |
|---|---|---|---|
| all | +0.069 [0.058, 0.079] | +0.170 [0.154, 0.188] | +0.041 [0.033, 0.049] |
| non-lanthanide | +0.045 [0.028, 0.060] | +0.300 [0.266, 0.332] | +0.042 [0.030, 0.054] |
| lanthanide | +0.056 [0.043, 0.071] | +0.102 [0.083, 0.121] | +0.043 [0.032, 0.055] |

## S14.3 Catastrophic-tail robustness (post hoc)

185 events (> 10 eV/atom), 116 materials, 85 chemical systems; 0 with u = +∞. Recall of the top fraction within each pressure:

| Score | 1eV_top5 | 1eV_top10 | 1eV_top20 | 5eV_top5 | 5eV_top10 | 5eV_top20 | 10eV_top5 | 10eV_top10 | 10eV_top20 | 95% CI (10 eV, top 10%) |
|---|---|---|---|---|---|---|---|---|---|---|
| u_lat_max | 0.15 | 0.32 | 0.52 | 0.59 | 0.83 | 0.96 | 0.77 | 0.96 | 1.00 | [0.92, 0.99] |
| strain | 0.10 | 0.21 | 0.46 | 0.12 | 0.42 | 0.87 | 0.11 | 0.51 | 0.94 | [0.37, 0.69] |
| lookup | 0.19 | 0.32 | 0.48 | 0.56 | 0.74 | 0.82 | 0.72 | 0.89 | 0.91 | [0.81, 0.93] |
| delta_max_mptrj | 0.06 | 0.12 | 0.29 | 0.05 | 0.08 | 0.24 | 0.04 | 0.06 | 0.21 | [0.02, 0.12] |
| element_rarity | 0.03 | 0.11 | 0.23 | 0.01 | 0.09 | 0.20 | 0.01 | 0.06 | 0.16 | [0.01, 0.10] |

## S14.4 Per-element offset alignment between references: first version (superseded)

This version gave each structure the unweighted mean of per-element offsets, ignoring stoichiometry; it is wrong (v9 audit V1) and is kept only for transparency. See S14.5.

Offsets estimated on E005 materials, applied to E010 materials.

| Class | P (GPa) | n | agreement raw → aligned | MAE ratio raw → aligned | B(u) Alexandria / MatPES / MatPES aligned |
|---|---|---|---|---|---|
| non_lanthanide | 25 | 1574 | 0.69 → 0.64 | 2.1 → 4.2 | 0.26 / -0.07 / -0.32 |
| non_lanthanide | 50 | 1549 | 0.82 → 0.73 | 1.6 → 2.9 | 0.20 / 0.03 / -0.18 |
| non_lanthanide | 75 | 1564 | 0.91 → 0.76 | 1.3 → 2.0 | 0.16 / 0.07 / -0.09 |
| non_lanthanide | 100 | 1567 | 0.94 → 0.71 | 1.2 → 1.7 | 0.17 / 0.11 / 0.03 |
| non_lanthanide | 125 | 1567 | 0.96 → 0.68 | 1.2 → 1.6 | 0.20 / 0.16 / 0.08 |
| non_lanthanide | 150 | 1432 | 0.97 → 0.66 | 1.1 → 1.4 | 0.24 / 0.18 / 0.08 |
| lanthanide | 25 | 1720 | 0.15 → 0.18 | 17.5 → 10.8 | 0.19 / 0.31 / 0.31 |
| lanthanide | 50 | 1633 | 0.31 → 0.36 | 10.1 → 6.4 | 0.29 / 0.42 / 0.36 |
| lanthanide | 75 | 1638 | 0.49 → 0.57 | 5.9 → 3.8 | 0.41 / 0.50 / 0.36 |
| lanthanide | 100 | 1715 | 0.65 → 0.67 | 4.6 → 3.5 | 0.49 / 0.59 / 0.34 |
| lanthanide | 125 | 1719 | 0.74 → 0.72 | 3.2 → 2.6 | 0.50 / 0.61 / 0.34 |
| lanthanide | 150 | 1561 | 0.80 → 0.73 | 2.5 → 2.2 | 0.51 / 0.62 / 0.35 |

## S14.5 Stoichiometry-weighted offset alignment (post hoc; corrects S14.4)

Per pressure, the per-atom difference between the references' errors is regressed on element atom fractions (E005 materials) and applied to the disjoint E010 materials. Script `research/audit/reference_offset_alignment_v2.py` (committed before running, after the (AI) auditor's numbers were known).

Out-of-sample R²: huber: N_25 0.87, L_25 0.97, N_50 0.88, L_50 0.59, N_75 0.67, L_75 0.29, N_100 0.38, L_100 0.07, N_125 0.22, L_125 0.04, N_150 0.12, L_150 0.02; ols: N_25 0.84, L_25 0.97, N_50 0.62, L_50 0.67, N_75 -0.81, L_75 0.40, N_100 -4.54, L_100 0.26, N_125 -5.65, L_125 0.23, N_150 -5.19, L_150 0.22

| Fit | Class | P | agreement raw → aligned | MAE ratio raw → aligned | B(u) Alexandria / MatPES raw / aligned |
|---|---|---|---|---|---|
| huber | N | 25 | 0.69 → 0.97 | 2.1 → 1.1 | 0.26 / -0.07 / 0.27 |
| huber | N | 50 | 0.82 → 0.98 | 1.6 → 1.1 | 0.20 / 0.03 / 0.19 |
| huber | N | 75 | 0.91 → 0.98 | 1.3 → 1.1 | 0.16 / 0.07 / 0.15 |
| huber | N | 100 | 0.94 → 0.98 | 1.2 → 1.1 | 0.17 / 0.11 / 0.15 |
| huber | N | 125 | 0.96 → 0.98 | 1.2 → 1.1 | 0.20 / 0.16 / 0.19 |
| huber | N | 150 | 0.97 → 0.98 | 1.1 → 1.1 | 0.24 / 0.18 / 0.22 |
| huber | L | 25 | 0.15 → 0.61 | 17.5 → 2.0 | 0.19 / 0.31 / 0.32 |
| huber | L | 50 | 0.31 → 0.74 | 10.1 → 2.7 | 0.29 / 0.42 / 0.43 |
| huber | L | 75 | 0.49 → 0.83 | 5.9 → 2.5 | 0.41 / 0.50 / 0.48 |
| huber | L | 100 | 0.65 → 0.88 | 4.6 → 3.0 | 0.49 / 0.59 / 0.55 |
| huber | L | 125 | 0.74 → 0.91 | 3.2 → 2.4 | 0.50 / 0.61 / 0.57 |
| huber | L | 150 | 0.80 → 0.92 | 2.5 → 2.1 | 0.51 / 0.62 / 0.57 |
| ols | N | 25 | 0.69 → 0.92 | 2.1 → 1.1 | 0.26 / -0.07 / 0.26 |
| ols | N | 50 | 0.82 → 0.79 | 1.6 → 1.4 | 0.20 / 0.03 / -0.00 |
| ols | N | 75 | 0.91 → 0.48 | 1.3 → 2.0 | 0.16 / 0.07 / -0.22 |
| ols | N | 100 | 0.94 → 0.26 | 1.2 → 3.1 | 0.17 / 0.11 / -0.18 |
| ols | N | 125 | 0.96 → 0.26 | 1.2 → 3.2 | 0.20 / 0.16 / -0.13 |
| ols | N | 150 | 0.97 → 0.25 | 1.1 → 3.1 | 0.24 / 0.18 / -0.09 |
| ols | L | 25 | 0.15 → 0.54 | 17.5 → 2.1 | 0.19 / 0.31 / 0.26 |
| ols | L | 50 | 0.31 → 0.55 | 10.1 → 2.9 | 0.29 / 0.42 / 0.31 |
| ols | L | 75 | 0.49 → 0.42 | 5.9 → 3.3 | 0.41 / 0.50 / 0.26 |
| ols | L | 100 | 0.65 → 0.31 | 4.6 → 3.8 | 0.49 / 0.59 / 0.29 |
| ols | L | 125 | 0.74 → 0.33 | 3.2 → 2.8 | 0.50 / 0.61 / 0.30 |
| ols | L | 150 | 0.80 → 0.38 | 2.5 → 2.3 | 0.51 / 0.62 / 0.29 |

Neither fit was designated primary before running; Huber is reported as primary because the difference is heavy-tailed (median-based out-of-sample R² below; script `research/audit/alignment_estimator_sensitivity.py`). Intervals refitting the alignment in each resample are essentially identical (N [−0.121, +0.024], L [+0.203, +0.306]).

B(150) − B(25) with 95% CI (1,000 chemsys resamples):

| Fit | Class | MatPES raw | MatPES aligned | Alexandria |
|---|---|---|---|---|
| huber | N | +0.253 [+0.176, +0.326] | -0.049 [-0.119, +0.017] | -0.025 [-0.097, +0.044] |
| huber | L | +0.312 [+0.264, +0.357] | +0.253 [+0.198, +0.311] | +0.327 [+0.266, +0.393] |
| ols | N | +0.253 [+0.176, +0.326] | -0.348 [-0.428, -0.275] | -0.025 [-0.097, +0.044] |
| ols | L | +0.312 [+0.264, +0.357] | +0.027 [-0.035, +0.095] | +0.327 [+0.266, +0.393] |
