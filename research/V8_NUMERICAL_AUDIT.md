# V8 numerical audit

**Scope.** `paper/manuscript_v8.md`: abstract, §3 (counts), §4–§6, Tables 3–13, Appendix A. The manuscript was not modified.

**Method.**
- **Source tracing.** Every number was traced to a result file:
  - `research/results/*.json` (STEP4, E001–E006, E010, E004, E005);
  - `results/stage2/*.json` and `results/pilot/stage1_gate__latent_kaggle.json`;
  - `research/audit/v7_numeric_audit_output.json` and `research/audit/v7_lanthanide_subset.json`.
- **Read-only recomputation.** Numbers with no source file were recomputed from the per-structure predictions, using `pbu.stage2.load` and the E010 `prepare()`. The scripts are `/private/tmp/claude-501/s/448233387458/scratchpad/v8audit/recompute.py`, `recompute2.py` and `recompute3.py`, and their output is in `recompute_out.json`.
  - The new bootstrap in `recompute3.py` uses 1,000 resamples grouped by chemical system, with seed 1.
- **Rounding.** Values are compared at the precision the manuscript prints.

**Status legend.**
- **VERIFIED:** matches the source file or the recomputation.
- **DISCREPANCY:** differs from the source, is mislabelled, or is contradicted by another result.
- **UNVERIFIABLE:** no machine-readable source exists, and the value was not recomputed.

## 1. Claim table

### Counts and data (abstract, §1.6, §2.5, §3)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| 64,085 structures, 9,155 materials, 7,982 chemical systems, 85 elements, 1–6 atoms | abstract, §3.1 | recompute; v7 audit `counts` | VERIFIED | |
| 54.7% of structures contain a lanthanide | §3.1 | recompute | **DISCREPANCY** | 54.7% is the **test** split (13,937 / 25,480). All 64,085 structures: **55.2%**. See D6. |
| "55% of structures" | §4.2 | recompute | VERIFIED | |
| 38,219 WBM-MatPES structures = 18,980 (E005) + 19,239 (E010); 0 failures | abstract, §3.1, §3.3 | `E005_wbm_matpes.json`, `E010_confirmation.json` meta | VERIFIED | |
| Splits 25,809 / 12,796 / 25,480; per pressure 3,687 / 1,828 / 3,640 | §3.4 | v7 audit counts; recompute | VERIFIED | |
| *u*<sub>lat</sub> = +∞ for 1.6% of structures | §3.5 | recompute | **DISCREPANCY (minor)** | Calibration 1.60%, validation 1.53%, test 1.40%, all structures 1.51%. The printed value holds only for the calibration split. See D9. |

### Accuracy (§4.1, Table 4)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| Table 4, all 21 MAE cells | Table 4 | recompute; v7 audit `accuracy_test` | VERIFIED | |
| Median ΔE at 150 GPa: +426 (MACE-MP-0), −157 (ORB-v3) | §4.1 | recompute | VERIFIED, split not stated | These are calibration-split values. The test split gives +401 and −155, and Table 4 next to them is on test. See D12. |
| ORB-v3 offset +66 → 5.5 meV/atom after correction | §4.1 | recompute2 | VERIFIED in substance, mixed statistics | +66 is the test median *signed* error (65.8). 5.5 is the calibration median *absolute* error after correction (5.54; test 5.76). The corrected median signed error is −0.5 to −0.7. See D10. |
| MAE at 150 GPa: 0.96 (N) and 2.89 (L) eV/atom | §4.1 | recompute: 0.960, 2.894 | VERIFIED | |
| 185 structures > 10 eV/atom between 25 and 150 GPa; maximum 186 eV/atom; mostly Y and lanthanide compounds | §4.1, §3.7 | recompute: 185 (2 at 100, 67 at 125, 116 at 150 GPa), max 186.0 at 150 GPa, 91.9% contain Y or a lanthanide | VERIFIED | |
| F-abs rate: MACE-MP-0 34% → 96%; ORB-v3 range 64–93% | §4.1 | recompute | VERIFIED | ORB-v3 is non-monotone (84% at 0 GPa). "Range" is accurate. |

### RQ1 (§4.2, Tables 5–6)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| Table 5: all 24 *B* values and 6 differences with intervals; "Blind" column | Table 5 | `stage1_gate__latent_kaggle.json` | VERIFIED | |
| *u*<sub>lat</sub> 0.39 → dip → 0.45; *V*<sub>seed</sub> −0.02 → 0.47 | §4.2 | gate file | VERIFIED | |
| Test 0.38 → 0.49, +0.107 [+0.065, +0.148] | §4.2 | `physics_test.json`: 0.1066 [0.0647, 0.1478] | VERIFIED | The v7 N3 issue is fixed. |
| ORB-v3 \|*B*\| ≤ 0.09; force *B* 0.55–0.59 | §4.2 | gate file (max 0.0949); `physics_test.json`, mean head 0.548–0.594 | VERIFIED | |
| ORB-v3 offset-corrected: −0.30 [−0.35, −0.25]; TP −0.21 [−0.27, −0.14] | §4.2 | gate file | VERIFIED | |
| Non-lanthanide 0.38 at 0 GPa, 0.23–0.30 at 25–150 GPa; lanthanide 0.35 → 0.15 → 0.56 | §4.2, Table 6 | STEP4 `BC.B.e`; recompute | VERIFIED | |
| Non-lanthanide *B*(150) − *B*(0): calibration −0.18 [−0.25, −0.10] | §4.2 | `v7_lanthanide_subset.json`: −0.178 [−0.247, −0.104] | VERIFIED | |
| Non-lanthanide *B*(150) − *B*(0): test −0.08 [−0.15, **−0.01**] | §4.2, Table 6 | `v7_lanthanide_subset.json`: −0.081 [−0.148, **−0.0049**] | **DISCREPANCY (minor)** | The upper bound rounds to −0.00, not −0.01. A fresh bootstrap gives [−0.154, −0.011], so the bound sits at zero within Monte Carlo error. See D7. |
| "Non-lanthanide, above 25 GPa: it does not decline" | §4.2; RQ1 answer | recompute3 | **DISCREPANCY (moderate)** | Alexandria *B*(150) − *B*(25), non-lanthanide: calibration **−0.05 [−0.12, +0.02]** (0.26 → 0.16 at 75 GPa → 0.21); test **+0.03 [−0.05, +0.09]**. Both splits are inconclusive, and the gate split's point estimate is a decline. See D4. |
| E010 *B* values: N −0.07 / 0.03 / 0.11 / 0.18 | Table 6 | `E010_confirmation.json` | VERIFIED | |
| E010 *B* values: L 0.31 / 0.42 / 0.59 / **0.63** | Table 6 | `E010_confirmation.json`: *B*<sub>L</sub>(150) = 0.62460 | **DISCREPANCY (trivial)** | Rounds to **0.62**. `E007_RESULTS.md` carries the same error. |
| E005 non-lanthanide row: −0.08 / 0.09 / 0.20 / 0.26; n = 9,314 | Table 6 | `E005_wbm_matpes.json` `no_lanthanides` | VERIFIED | |
| Structure counts 11,543 / 13,937 / 9,253 / 9,986 | Table 6 | STEP4 n; E010 strata | VERIFIED | |
| E010 differences +0.25 [+0.18, +0.33], +0.31 [+0.26, +0.36], H3 +0.06 [−0.03, +0.15] | abstract, §4.2, Table 6 | `E010_confirmation.json` | VERIFIED | |
| "below 0.19 on WBM-MatPES" | RQ1 answer | E010 max 0.18; **E005 non-lanthanide reaches 0.26** | **DISCREPANCY (minor)** | True only for E010. See D8. |

### RQ2 (§4.3, Table 7)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| R² 0.49 (25 GPa), 0.55 (150 GPa); lanthanide 0.52 → 0.70 with strain | §4.3; abstract "about half" | STEP4 `A_composition` | VERIFIED | |
| "residual after removing **per-element** offsets": 0.04 (L −0.06, N 0.22); abstract "tracked per-element error offsets" | §4.3 heading and text; abstract; RQ2 answer | STEP4 `BC.B` and `pbu/step4_info.py::labels` | **DISCREPANCY (major)** | 0.04 is Spearman with `L3_resid` = \|ΔE − pressure bias − **per-material** mean offset\|. With the **per-element** offset-corrected label (`L2`), *u* still gives **0.48** at 150 GPa, almost the raw 0.49. Its correlation with the \|per-material offset\| itself is only 0.12 (L: 0.01). See D1. |
| Partial correlations 0.49 / 0.36 / 0.11 | §4.3 | STEP4 `BC.partial` (150 GPa) | VERIFIED | The 0.11 controls for strain *and* the stress-error proxy F2 (D4.1). The text names both, so this is acceptable. |
| Lookup matches *u* at 0 GPa and exceeds it above; mean +0.078 [0.055, 0.099] | §4.3 | `v7_numeric_audit_output.json`: 0.0776 [0.0563, 0.1005] | VERIFIED point; interval **UNVERIFIABLE** | The printed interval comes from an unsaved inline run, and the saved recomputation gives [0.056, 0.100]. See D11. |
| Strain 0.39–0.61 vs 0.23–0.30 (N); 0.38–0.62 vs 0.32–0.56 (L); 25 GPa 0.18 vs 0.27 and 0.13 vs 0.15 | §4.3 | recompute | VERIFIED | |
| natoms \|*B*\| ≤ 0.11 (MACE-MP-0), ≤ 0.15 (ORB-v3); density down to −0.51 | §4.3 | recompute: 0.113, 0.144, −0.511 | VERIFIED | The v7 N6 issue is fixed. |
| Table 7, all 24 cells and 6 means with intervals | Table 7 | `E001_chemprior.json` | VERIFIED | |
| ORB-v3 lookup 0.57; 0.88 at 0 GPa; head + lookup −0.078 [0.070, 0.087] | §4.3 | E001; `E006_shift_strata.json`: −0.0775 [−0.087, −0.070] | VERIFIED | |

### RQ3 (§4.4, Tables 8–9)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| Table 8, all 54 cells | Table 8 | `STEP4_f1only.json` | VERIFIED | |
| Strain 0.48 vs *u* 0.38 | §4.4 | f1only A | VERIFIED | |
| *u* beyond strain +0.05 [+0.04, +0.06] (N), +0.02 (L); strain beyond *u* +0.15 | abstract | f1only | VERIFIED | +0.15 is the all-structures value, while the adjacent numbers are by class (N alone: +0.27). Wording is mixed; see D16. |
| "only the non-lanthanide increment reaches [the threshold]" | §4.4 | f1only | **DISCREPANCY (scope)** | True for MACE-MP-0. **ORB-v3 lanthanide reaches the threshold more clearly:** +0.071 [0.055, 0.089] in Spearman and AUROC +0.049 [0.032, 0.066]. See D3. |
| Pressure mismatch: +0.002 to +0.024 | §4.4 | STEP4 D-1 | VERIFIED | |
| Lookup gains +0.03 to +0.05 (MACE-MP-0); labels add +0.23 to +0.31 (ORB-v3); head +0.007 / +0.071 | §4.4 | f1only | VERIFIED | |
| Tail table: 185 / 2,527 events; 96 / 51 / 89%; 32 / 21 / 32%; none with *u* = ∞; ORB-v3 has no error > 10 eV | §4.4, abstract, §5.3 | STEP4 `BC.tail` | VERIFIED | |
| Table 9: AUROCs, ΔAUROC intervals, NC1 *p*, pressure-only permuted gain, 108/108 and 72/108, "+0.01 to +0.05", 89% singletons | Table 9, §4.4 | `r2_test.json`, `E002_nc1b.json`, `s5_grid_test.json`, v7 audit `nc1_groups` | VERIFIED | |

### RQ4 (§4.5, Table 10)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| Rank agreement 0.69 / 0.97 (N), 0.15 / 0.80 (L) | §4.5, abstract, §5.4 | E010 S6 | VERIFIED | |
| MAE vs MatPES 114 / 1,010 and 762 / 7,131 | §4.5 | recompute: 113.9 / 1,009.6; 762.5 / 7,131.1 | VERIFIED | |
| Table 10, all five effects, intervals and verdicts | Table 10 | `E010_confirmation.json`; `E010_independent_check.json` | VERIFIED | |
| "reproduced to four decimals by an independently written check" | §4.5 | independent check | VERIFIED | Covers point estimates only, not intervals. |
| Raw outputs sealed before analysis | §4.5 | commits e661ad1 (16:01) before 0fc2990 (16:13); independent check feeeaa8 (13:45) before outcomes | VERIFIED | |
| S2 strain − *u*: +0.36 [+0.31, +0.41] (N), −0.13 [−0.17, −0.10] (L) | §4.5 | E010 secondary | VERIFIED | S2 uses strain relative to 25 GPa (`strain25`), not *S* = 1 − *V*(*P*)/*V*(0). The text does not say so. |
| "errors against the second reference were **seven times larger**" | §5.4 | recompute (E010, same structures) | **DISCREPANCY (moderate)** | Lanthanide MAE, MatPES vs Alexandria: 762 vs 44 meV/atom at 25 GPa (**17×**); 7,131 vs 2,849 at 150 GPa (**2.5×**). The 7× figure is lanthanide vs non-lanthanide against MatPES (7,131 / 1,010). See D2. |

### RQ5 (§4.6, Tables 11–12)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| Table 11, all 32 coverages and 8 intervals at 150 GPa | Table 11 | `calibration_v2_test.json` | VERIFIED | |
| Per-pressure 0.89–0.92; half-width 51 meV → 1.8 eV | §4.6 | calibration_v2; v7 audit independent coverage | VERIFIED | |
| ENCE: 0.13–0.24 and 0.18–0.29 (MACE-MP-0); 0.10–1.12 and 0.04–1.02 (ORB-v3) | §4.6 | `calibration_test.json` | VERIFIED | Source is the superseded file. ENCE does not depend on the quantile, so this is acceptable. |
| Table 12, all rows | Table 12 | `E004_extrap_final.json`; STEP4 `E004_robust_IS` | VERIFIED | |
| 1.7 vs 3.1 eV excluding > 10 eV; median 1.05 vs 0.64; 0.825 < 0.85; 461 vs 471; own uncertainty 0.74 / 0.67 | §4.6 | same | VERIFIED | Note: the deviation-only scale, which is not in Table 12, has mean IS 1,646 excluding > 10 eV, below the pre-registered 1,668. "Lowest mean IS" holds only with outliers included. |
| E005 coverage 0.38–0.84 (all), 0.60–0.89 (N), lowest at 25 GPa | §4.6, abstract | E005 `coverage_alexandria_calibrated.C.mondrian` | VERIFIED | |

### Exploratory (§4.7, Table 13)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| Table 13, all 16 *B* values and MAE brackets | Table 13 | v7 audit `B_judge`; Table 4 | VERIFIED | ORB-v3/MatterSim at 150 GPa is 0.7450, a rounding boundary. |
| Deviation *B* up to 0.97 | §4.7 | 0.972 | VERIFIED | |
| R1 trend −0.32 [−0.39, 0.00] | §4.7 | `r1_test.json` | VERIFIED | |
| Variance ratio 45–3,270 | §4.7 | recompute2: ORB-v3 44.8 (100 GPa) to MatterSim 3,270 (150 GPa) | VERIFIED | Applies at 100–150 GPa only. The text does not give the pressure range. |
| Decomposition 70% / 27% | §4.7 | `error_decomposition_test.json`: 0.699 / 0.267 | VERIFIED | |
| 2.5–3.0× chance | §4.7 | `detection_imbalance_test.json` (v7: 2.49, 3.00) | VERIFIED | The v7 N8 issue is fixed. |
| 74.9% vs 80% random | §4.7 | `dft_selection_test.json`: C 0.749; frozen baseline **0.754** | VERIFIED, selective | The frozen-baseline comparator is omitted. See D15. |
| Polymorph 21% → 36%, AUROC 0.64 | §4.7 | `r3_case_study.json` | VERIFIED | Non-monotone: peak 40% at 125 GPa. |
| 13.8% overlap | §5.6 | v7 audit (omat24 overlap files) | VERIFIED (via v7) | |
| Scale-free R1 versions show no rise | §4.7 | `r1_scalefree_test.json` | UNVERIFIABLE (not checked) | |

### Evidential status (Table 3, Appendix A)

| Claim | Location | Source | Status | Note |
|---|---|---|---|---|
| ORB-v3 predictions existed "six minutes" before the gate criterion | Table 3 | — | UNVERIFIABLE | Not checked against file timestamps. |
| Tags `protocol-v6`, `protocol-v7-E004`, `protocol-E007`; amendment ce1322f; 94b4da2 committed before the strain-only run | Table 3, App. A | git | VERIFIED | |
| Detection gain ΔAUROC listed as "RQ2 context" | Table 3 | §4.4 places it under RQ3 | **DISCREPANCY (minor)** | See D13. |
| A6: "Stratified claims rest on E010" | App. A | abstract and §4.2 | **DISCREPANCY (minor)** | The non-lanthanide 0 GPa step in the abstract, and Table 8 by class, rest on exploratory Alexandria analyses; E010 has no 0 GPa data. See D14. |

## 2. Discrepancies ranked by severity

### Major

**D1. "Per-element offsets" is mislabelled.** This affects the abstract, the §4.3 heading and text, and the RQ2 answer.
- **What the code does.** `pbu/step4_info.py::labels` defines `L3_resid = |ΔE − bias(P) − off(material)|`, where `off` is each **material's** mean error over the seven pressures. The **per-element** correction fitted at 0 GPa is the separate label `L2`.
- **What the numbers show.** At 150 GPa, *u*<sub>lat</sub> vs `L2` = **0.48**, almost the raw 0.49. *u*<sub>lat</sub> vs \|per-material offset\| = 0.12, and only 0.01 in lanthanides. So *u* does not "track per-element error offsets". The defensible statement is that it carries almost no information about the residual left once the pressure-wide bias and each material's mean error are removed.
- **Origin.** `research/STEP4_RESULTS.md` (§B–C) carries the same mislabel.
- **Corrected text, §4.3 heading and text.** "**Material-level error rather than structure-specific residuals.** At 150 GPa, *u*<sub>lat</sub> correlates with |ΔE| at 0.49. With the residual left after removing the pressure-wide bias and each material's mean error across pressures, it correlates at only 0.04 (lanthanides −0.06; non-lanthanides 0.22). Removing per-element offsets fitted at 0 GPa does not reduce the correlation (0.48)."
- **Corrected text, abstract.** Replace "and it tracked per-element error offsets rather than structure-specific residuals" with "and it carried almost no information about the error left after removing each material's mean error across pressures (Spearman 0.04 at 150 GPa)".

### Moderate

**D2. §5.4: "its errors against the second reference were seven times larger" is not what the data show.**
- For the same lanthanide structures, MACE-MP-0's MAE against MatPES vs against Alexandria is 762 vs 44 meV/atom at 25 GPa (17×) and 7,131 vs 2,849 meV/atom at 150 GPa (2.5×).
- The 7× figure is lanthanide vs non-lanthanide MAE against MatPES (7,131 / 1,010). `E007_RESULTS.md` makes the same mis-statement.
- **Corrected text:** "…was 0.15 at 25 GPa for lanthanide compounds, and its errors against the second reference were 2.5 (150 GPa) to 17 (25 GPa) times larger than against the first for the same structures."

**D3. "ORB-v3's confidence head carried no energy-error information" is overstated.** This appears in the abstract, contribution 1, the RQ3 answer, §5.1 and §6.
- Its stand-alone *B* is at chance.
- Beyond strain, however, it adds +0.071 [0.055, 0.089] in Spearman and +0.049 in AUROC in lanthanide compounds, and +0.022 [0.013, 0.031] in all structures. The lanthanide increment exceeds the paper's own pre-set meaningful-gain threshold.
- §4.4's "only the non-lanthanide increment reaches it" is true only for MACE-MP-0.
- **Corrected abstract text:** "ORB-v3's confidence head did not rank energy errors on its own (|*B*| ≤ 0.09). Its only gain was a conditional, unexplained increment beyond strain in lanthanide compounds (+0.07)."
- **Corrected §4.4 text:** "…for MACE-MP-0, only the non-lanthanide increment reaches it, and only exactly. ORB-v3's lanthanide increment (+0.071 [0.055, 0.089]) also exceeds it."
- **Corrected RQ3 answer:** "ORB-v3's confidence head has no stand-alone value for energies; its conditional increment in lanthanide compounds is unexplained."

**D4. Non-lanthanide "does not decline above 25 GPa" on Alexandria is stated without an interval, and the gate split shows a point decline.** This affects §4.2 (the non-lanthanide above-25 GPa bullet and the RQ1 answer) and contribution 1.
- Recomputed *B*(150) − *B*(25), with 1,000 resamples grouped by chemical system:
  - calibration: −0.05 [−0.12, +0.02] (0.26 → 0.16 at 75 GPa → 0.21);
  - test: +0.03 [−0.05, +0.09].
- Only E010, which starts from a reference-dependent *B*(25) = −0.07, establishes a rise.
- **Corrected §4.2 bullet:** "**Non-lanthanide, above 25 GPa.** On Alexandria there is no clear change: *B*(150) − *B*(25) = −0.05 [−0.12, +0.02] on calibration and +0.03 [−0.05, +0.09] on test. On WBM-MatPES (E010) the pre-registered rise was established, from a starting point near zero."
- **Corrected RQ1 answer:** "Above 25 GPa, MACE-MP-0's uncertainty does not go blind in lanthanide compounds under either reference. For non-lanthanide compounds it shows no clear change on Alexandria and rises on WBM-MatPES."

**D5. "Strain alone ranked errors better" is unqualified in the abstract, §5.1 and §6.** On the second reference, the pre-specified E010 secondary analysis S2 finds the opposite for lanthanides: *u* is ahead by 0.13 [0.10, 0.17]. §4.5 reports this, but the summaries do not.
- **Corrected abstract text:** "On Alexandria, strain alone ranked errors better… (on WBM-MatPES this held for non-lanthanide compounds, +0.36, but reversed for lanthanide compounds, where reference offsets confound the comparison)."
- §5.1 and §6 need the matching qualifier "on the primary reference and, under the second reference, for non-lanthanide compounds".

### Minor

**D6. §3.1 lanthanide share.**
- **Corrected text:** "**Lanthanides:** 55.2% of structures (54.7% of the test split) contain a lanthanide (La–Lu)."

**D7. Rounding of the test interval, in §4.2 and Table 6.** The source upper bound is −0.0049.
- **Corrected text:** "−0.08 [−0.15, −0.005] on test". At two decimals this is [−0.15, −0.00], which should be described as touching zero.

**D8. §4.2 RQ1 answer: "below 0.19 on WBM-MatPES".**
- **Corrected text:** "below 0.30 on Alexandria and at most 0.18 (E010) or 0.26 (E005) on WBM-MatPES."

**D9. §3.5: "(1.6% of structures)".**
- **Corrected text:** "(1.5% of structures; 1.4% of the test split)".

**D10. §4.1 ORB-v3 offset.** The offset (median signed error) and the corrected value (median absolute error) are different statistics, from different splits.
- **Corrected text:** "Its median offset of +66 meV/atom at 0 GPa (test) vanishes after a per-element correction fitted at 0 GPa on calibration (median −0.7 meV/atom; median absolute error 5.8 meV/atom), so it is a difference in DFT settings."

**D11. §4.3: the interval "0.078 [0.055, 0.099]" is not in any saved file.**
- **Corrected text:** "0.078 [0.056, 0.100]" (from `research/audit/v7_numeric_audit_output.json`), or save the original computation.

**D12. §4.1: the split is not stated for the medians.**
- **Corrected text:** "(calibration split: median ΔE +426 meV/atom … −157 meV/atom; test: +401 and −155)".

**D13. Table 3 cites the wrong research question.**
- **Corrected text:** "Detection gain ΔAUROC of *C* (RQ3 context)".

**D14. Appendix A6 overstates what rests on E010.**
- **Corrected text:** "Stratified claims above 25 GPa rest on E010. The non-lanthanide step between 0 and 25 GPa and the stratified incremental-value results (Table 8) remain exploratory."

**D15. §4.7 selective DFT recomputation omits the comparator.**
- **Corrected text:** "Recovering 80% of failures with *C* requires recomputing 74.9% of structures, against 75.4% with the frozen baseline and 80% at random."

**D16. Wording and scope.**
- **Abstract.** "+0.15 beyond uncertainty" is the all-structures value placed next to per-class values. Write "strain added +0.27 (non-lanthanide) and +0.07 (lanthanide) beyond uncertainty".
- **§4.2.** "was established" is the protocol verdict, but H1-N starts from *B*(25) = −0.07, which the paper calls reference-dependent. Add "(from a reference-dependent starting point near zero)".
- **§4.5.** "Conclusions for non-lanthanide compounds are robust to the reference" should read "Ranking conclusions for non-lanthanide compounds are robust to the reference; calibration is not (Section 4.6)."
- **§4.5, S2.** Note that it uses strain relative to the 25 GPa geometry.
- **§4.6.** "with the lowest mean interval score" holds only with outliers included. Excluding > 10 eV/atom, the deviation-only scale (1,646) is marginally below the pre-registered scale (1,668).

**D17 (trivial). Table 6, E010 lanthanide value at 150 GPa.** It is 0.6246, so 0.63 should be **0.62**.

## 3. Summary

- **Verified:** about 230 numerical cells and claims. That covers every value in Tables 4, 5, 7, 8, 9, 10, 11, 12 and 13, and all E010 and E005 numbers.
- **No sample size is wrong.** All CI brackets are correctly ordered.
- **Pre-registration labels** in the text match Table 3, except D13 and D14.
- **One major issue (D1).** An abstract-level interpretive claim rests on a mislabelled quantity: the residual removes per-*material*, not per-*element*, offsets, and per-element correction leaves the correlation unchanged.
- **Four moderate issues:** D2 (wrong 7× ratio), D3 (the ORB-v3 "no information" claim conflicts with its own Table 8), D4 (Alexandria non-lanthanide "does not decline" has no interval and is inconclusive on both splits), and D5 (the abstract's strain claim reverses for lanthanides on the second reference).
- **The remaining issues are minor** rounding, split-labelling and scoping issues.
- **Unverifiable:** the "six minutes" ORB-v3 timing; the scale-free R1 versions (S10, not checked); and the exact interval for lookup − *u*.
