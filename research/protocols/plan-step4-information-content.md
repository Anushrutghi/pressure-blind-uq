# Analysis plan (steps 4–5): what existing uncertainty estimates capture, what they miss, and whether label-free alternatives add value

**Status.** Written 2026-12-17 during the E010 run. It is **not to be executed until** the E010 frozen analysis, its independent verification and the reassessment of the central claim (steps 1–3) are complete. It is committed now so that its design predates those results.

**Not a new method.** No new uncertainty estimator is proposed or fitted here. Every score is an existing one (u_lat_max, V_seed, ORB-v3 confidence head) or a fixed, pre-listed physical quantity.

**Evidence class.** *Exploratory.* The Alexandria test split has been seen. Results are reported as effect sizes with 95% grouped-bootstrap intervals, with no confirmatory claims. All analyses are stratified by lanthanide presence (N/L) and use the reporting commitments in `research/E007_PROTOCOL_DEVIATIONS.md` (items 11–14).

## Fixed inputs

| Item | Definition |
|---|---|
| Models | MACE-MP-0 (u_lat_max primary; V_seed secondary); ORB-v3 (u_orbconf_mean) |
| Fit / evaluate | Fit on the Alexandria calibration split; evaluate on the Alexandria test split. Supplementary evaluation on the E005 MatPES labels (test chemsys) for MACE |
| Labels | (L1) \|ΔE\| per atom; (L2) offset-corrected \|ΔE\| (v6 secondary label); (L3) error components from the existing decomposition (material offset, residual); (L4) \|e(P) − e(0)\| per material; (L5) force RMSE; (L6) \|P_pred − P_dft\| |
| Label-free physical signals (fixed list) | (F1) compression strain 1 − V(P)/V(0) of the same material; (F2) \|P_pred − P_target\| (the model's stress at the DFT geometry versus the target pressure). **Near-label-free:** (F3) F_maxerr, the maximum force error against DFT forces, which are ≈ 0 at relaxed geometries (data audit: median DFT fmax 0.002 eV/Å). It is reported separately and never pooled with F1/F2. |
| Trivial controls | number of atoms; density |
| Supervised reference | chemistry × pressure lookup (E001), reported as "what calibration labels buy", not as a cheap alternative |
| Bootstrap | Grouped by chemical system; 1,000 resamples; seed 20261219. Intervals are conditional on models fitted on calibration (stated) |

## A. What the existing estimates are made of (label-free)

Within each pressure, regress rank(u) on:
- (i) element-presence indicators;
- (ii) F1;
- (iii) both;

using chemsys-grouped 5-fold cross-fitting on calibration. Report out-of-fold R² for each.

**Question:** is u mostly a composition and compression indicator?

## B. What they capture about error

- B(P) for u against labels L1–L6.
- Partial within-pressure Spearman of u with L1, controlling for:
  - (a) the lookup;
  - (b) F1 + F2;
  - (c) both.
- Method: Spearman of rank residuals after regressing ranks on the control ranks, fitted on test, within pressure. This is descriptive.

**Question:** which error components does u track, and how much of its ranking survives cheap controls?

## C. What they miss

1. **Reverse partial correlation:** the partial Spearman of each of F1, F2 and F3 with L1, given u.
2. **Catastrophic tail:** recall of |ΔE| > 1 eV/atom and > 10 eV/atom among the top 10% of structures by each score, within pressure, against the random rate. Cells with fewer than 20 events are reported as insufficient.

## D–E. Incremental value (the main test)

Per pressure, scores are rank-transformed using the calibration ECDF. Fit on calibration:

| Model | Inputs |
|---|---|
| M_u | u |
| M_LF | F1 + F2 |
| M_LF+u | F1 + F2 + u |
| M_LK | lookup |
| M_LF+u+LK | F1 + F2 + u + lookup |

**Model types:**
- logistic regression for F-abs (> 25 meV/atom) and for catastrophic error (> 250 meV/atom; only at pressures with ≥ 50 events);
- linear regression on rank(\|ΔE\|) for ranking.

**Reported on test:**
- mean within-pressure Spearman and AUROC;
- the increments, with intervals:
  - **value of u beyond label-free physics** = M_LF+u − M_LF;
  - **value of physics beyond u** = M_LF+u − M_u;
  - **value of labels** = M_LF+u+LK − M_LF+u.

Repeat with F3 added (near-label-free), reported separately. Repeat for MACE on the E005 MatPES labels, using models fitted on Alexandria calibration.

## F. Outlier robustness

Every result in A–E is repeated:
- (i) on all structures;
- (ii) excluding |ΔE| > 10 eV/atom;
- (iii) by stratum (N/L).

For calibration, the E004 candidates, **including `feat`**, are re-reported with the median and 90th-percentile interval score alongside the mean. This uses the existing final outputs; any re-run to obtain per-structure scores uses the tagged E004 code unchanged.

## Step 5 decision rule: is the original research question still coherent?

Fixed now, before results.
- **Meaningful increment:** ΔAUROC ≥ 0.02 **or** Δ(mean Spearman) ≥ 0.05, with the 95% interval excluding 0.
- **Coherent as posed:** the value of u beyond label-free physics is meaningful for MACE-MP-0 in **both** strata. The research question "does uncertainty stay informative under compression?" then remains well-posed, and v8 keeps it, with the E010 qualification.
- **Reframe:** the value of u beyond label-free physics is not meaningful in either stratum (interval includes 0 or effect below the threshold). The question becomes "what do uncertainty estimates measure under compression, and do they add anything to physical indicators?" "Blindness" is then the wrong frame, because u's ranking would be explained by compression itself.
- **Mixed:** meaningful in one stratum only. Keep the question, restrict the claim to that stratum, and state the restriction in the title and abstract.
- **Reference dependence:** if the conclusion differs between Alexandria and MatPES labels, it is classified as reference-dependent and not generalised.
