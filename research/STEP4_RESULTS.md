# Step 4 — Information content, label-free baselines, incremental value, outlier robustness

Plan: `research/protocols/plan-step4-information-content.md` (commit f7619c2, written before any step-4 output).
Code: `pbu/step4_info.py` (8dfd415), `pbu/step4_f1only.py` (94b4da2, post-hoc correction, committed before running).
Outputs: `research/results/STEP4_information_content.json`, `research/results/STEP4_f1only.json`; logs in `research/logs/STEP4*.log`.
Status: **exploratory** (Alexandria test split, reused; no multiplicity correction). Bootstrap: 1,000 resamples grouped by chemical system, seed 20261219. Intervals for fitted models are conditional on the fitted maps.

Strata (test split): All n = 25,480 (3,193 chemsys after filtering); non-lanthanide N n = 11,543 (1,416); lanthanide L n = 13,937 (1,777). Incremental analyses use 25–150 GPa (strain undefined at 0 GPa).

## A. How much of u is composition? (R² of u on element indicators, strain, both; within pressure)

| Model | Stratum | 25 GPa elements / strain / both | 150 GPa elements / strain / both |
|---|---|---|---|
| MACE-MP-0 | All | 0.49 / 0.00 / 0.51 | 0.55 / 0.16 / 0.66 |
| MACE-MP-0 | N | 0.53 / 0.03 / 0.55 | 0.50 / 0.03 / 0.59 |
| MACE-MP-0 | L | 0.50 / 0.16 / 0.57 | 0.52 / 0.47 / 0.70 |
| ORB-v3 | All | — | 0.46 / 0.21 / 0.59 |

About half of the variance of u_lat is explained by which elements are present; in lanthanide compounds at high pressure strain explains another large share.

## B–C. What does u rank? (MACE-MP-0, within-pressure Spearman)

- **Against different labels at 150 GPa (All):** |ΔE| 0.49; offset-corrected residual 0.04; per-element offset 0.12. **u tracks the per-element offset component, not the structure-specific residual** (in L: residual −0.06; in N: 0.22).
- **Partial correlation with |ΔE| at 150 GPa:** raw 0.49 → given lookup 0.36 → given strain + pressure mismatch 0.11 → given both 0.09. In N: 0.30 → 0.06 (given LF); in L: 0.56 → 0.11.
- **Tail recall (top 10% of u within each pressure, 25–150 GPa):** errors > 1 eV/atom (2,527 events): u 0.32, strain 0.21, lookup 0.32. **Errors > 10 eV/atom (185 events): u 0.96, strain 0.51, lookup 0.89.** None of the 185 has u = +∞; they concentrate in Y and lanthanide compounds (Y 66, Pr 53, Nd 52, Sm 47, La 43). ORB-v3 has no error > 10 eV/atom.

## D–E. Incremental value (fit on calibration, evaluate on test; mean within-pressure Spearman gain, AUROC gain for F-abs)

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

## F. Outlier robustness of the E004 interval scores (unseen pressures 125–150 GPa, test)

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

## Summary (what u captures, what it misses)

1. **Captures:** composition (≈ 50% of its variance), compression in lanthanide compounds, and catastrophic failures (96% recall of > 10 eV/atom errors in the top decile).
2. **Misses:** the structure-specific residual error once per-element offsets are removed (Spearman ≈ 0.04 at 150 GPa).
3. **Adds beyond strain:** +0.05 Spearman (N, at threshold), +0.02 (L), below the pre-set meaningful level in the pooled set. Strain adds +0.07 to +0.27 beyond u.
4. **ORB-v3 head:** no stand-alone information; small conditional value in lanthanides (+0.07), unexplained.
5. **Labels beyond strain + u:** +0.03 to +0.05 (MACE-MP-0), +0.23 to +0.31 (ORB-v3).

## Deviations from the step-4 plan (`research/protocols/plan-step4-information-content.md`, commit f7619c2)

| # | Deviation | When identified | Effect |
|---|---|---|---|
| D4.0 | Implementation decisions, fixed in code before any step-4 output existed (commit 8dfd415): strain is undefined at 0 GPa, so incremental summaries cover 25–150 GPa; models are fitted within stratum; the lookup used as a training input is cross-fitted over 5 chemsys folds | Before running | Clarification; no outcome had been seen |
| D4.1 | **The pressure-mismatch feature F2 = \|P_model − P_target\| is not label-free in substance.** At the DFT-relaxed geometry the DFT pressure equals the target to within ≈ 0.5 GPa (median P_dft 0.2–0.4 GPa above target), so F2 ≈ \|P_model − P_DFT\|. That is the model's stress error, a label (the plan's L6). After a model relaxation F2 is zero by construction. The plan listed F2 as label-free; that classification was wrong. **Added (post hoc):** a strain-only incremental test (M_F1, M_F1+u, M_F1+u+LK), committed before it was run (94b4da2) | During the main run. The problem was recognised from the definition and the P_pred/P_dft medians, before the strain-only results existed. The main-run MACE increments (with F2) had been seen. | Conclusions about label-free value rest on the strain-only test. The F1 + F2 results are reported as "physics plus a stress-error proxy" |
| D4.2 | The plan's repeat of D–E on MatPES labels is infeasible: E005/E010 stored no predicted stress (no F2), and WBM-MatPES has no 0 GPa geometry (no F1). E010's pre-specified S2 (strain from 25 GPa vs u on MatPES labels) stands in | Before running (in code docstring) | Narrower reference-robustness evidence for incremental value |
| D4.3 | The E004 robust interval scores use the tagged E004 functions, imported unchanged (`git diff protocol-v7-E004 -- pbu/e004_extrap.py` empty) | — | None |

## Erratum (2026-12-17, after the v8 numerical audit)
Sections B–C above label `L3_offset` / `L3_resid` as "per-element offset" and "offset-corrected residual". That is wrong.
- **`L3_offset`** is the |material offset|: each material's mean error across pressures, after removing the pressure-wide bias.
- **`L3_resid`** is the remaining pressure-specific residual.
- **The per-element offset-corrected label is `L2`.** u correlates with it at 0.48 at 150 GPa, almost the raw 0.49.

**Corrected reading.** u does not track fixed per-element or per-material offsets (B = 0.12 with |material offset|). It tracks how much a material's error grows under compression: B = 0.48 with |e(P) − e(0)| (`L4`). The summary point "Misses: the structure-specific residual" stands.
