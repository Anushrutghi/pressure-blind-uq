# V9 audit: numerical verification and referee assessment

**Scope.** `paper/manuscript_v9.md`. Every number that is new or changed relative to `paper/manuscript_v8.md` (from `diff`), the resolution of the v8 audit items D1–D17 and the v8 referee items C1–C3 and M1–M12, the evidential-status labels, the E011 protocol trail, and internal consistency. No existing file was modified and nothing was committed.

**Method.**
- **Source tracing** against:
  - `research/results/E011_model_strain.json` and `research/results/e011/`;
  - `STEP4_nonlinear.json`, `tail_robustness.json` and `reference_offset_alignment.json`;
  - `STEP4_information_content.json`, `STEP4_f1only.json`, `E004_extrap_final.json`, `E010_confirmation.json` and `results/stage2/r2_test.json`.
- **Read-only recomputation.** Scripts are in `/private/tmp/claude-501/s/448233387458/scratchpad/v9audit/`:
  - `e011.py` and `e011b.py`: E011 convergence, collapse and sensitivity;
  - `tab6.py`: Table 6 and the §4.2 intervals (seed 1, 500–1,000 resamples);
  - `align2.py`: a stoichiometry-weighted, element-additive reference alignment.
- Values are compared at the precision the manuscript prints.

**Status legend.**
- **VERIFIED:** matches the source or the recomputation.
- **DISCREPANCY:** wrong, mislabelled, or contradicted.
- **UNVERIFIABLE:** no saved source and not recomputed.

---

## 1. Verification table (new or changed content)

### Abstract

| Claim | Source | Status | Note |
|---|---|---|---|
| 64,085 / 9,155 / 38,219 | v8 audit | VERIFIED | |
| Non-lanthanide "Spearman ≤ 0.30" | test 0.23–0.30; E005 ≤ 0.26; E010 ≤ 0.18 | VERIFIED | |
| *u* beyond DFT strain +0.02 to +0.07; strain beyond *u* +0.07 to +0.30 | f1only (linear) + STEP4_nonlinear (GBT) | VERIFIED | The range mixes a linear analysis with a post hoc GBT analysis and is not tagged as such (V6). |
| E011 non-lanthanide +0.23 [+0.06, +0.39] | E011 G_N = 0.2305 [0.0621, 0.3897] | VERIFIED | |
| E011 lanthanide "+0.17 [+0.04, +0.31]" | G_L = −0.1735 [−0.3055, −0.0405] | VERIFIED | Sign reversed, as for *u* − strain. Consistent. |
| "where the model's own compression was unreliable" | E011 S1/S2 | Partly supported | See V4. Model collapses are actually more frequent for non-lanthanides. |
| 96% [92%, 99%] | tail_robustness: 0.962 [0.921, 0.993] | VERIFIED | Post hoc; not tagged in the abstract. |
| "For lanthanide compounds the two DFT references disagreed structure by structure" | reference_offset_alignment; auditor re-analysis | **DISCREPANCY (major)** | See V1. |
| Abstract length | 276 words | — | Above the 250-word limit of most target venues. |

### Methods (§2–§3)

| Claim | Source | Status | Note |
|---|---|---|---|
| Table 1, full-text characterisation of [4], [7], [17], [18] (e.g. "26% coverage for nominal 90%") | no saved reading notes; `research/literature/` last changed in v7 | UNVERIFIABLE | |
| §3.1: 55.2% (54.7% test) | v8 audit | VERIFIED | D6 fixed. |
| §3.1: MatPES 680 eV, no *U*, no corrections | not traced | UNVERIFIABLE | Alexandria settings are still not stated. |
| §3.5: 1.5% *u* = ∞ | v8 audit (1.51%) | VERIFIED | D9 fixed. |
| §3.7: blindness rule, TP definition | gate description | VERIFIED in substance | "Frozen baseline" (Table 9) is still undefined. |

### §4.1–§4.2 and Table 6

| Claim | Source | Status | Note |
|---|---|---|---|
| §4.1: +426 (calibration); +66 (test); 5.5 (calibration) | v8 audit | VERIFIED | Splits now named (D12 fixed). Still compares a signed median with a median absolute error (V15). |
| −0.08 [−0.15, −0.005] (test, *B*(150) − *B*(0), non-lanthanide) | v7 lanthanide subset (−0.0049) | VERIFIED | D7 fixed. |
| +0.025 [−0.045, +0.092] (test); −0.052 [−0.126, +0.016] (calibration) | recompute: +0.025 [−0.044, +0.097]; −0.052 [−0.127, +0.018] | VERIFIED; intervals have no saved source | Points match exactly; intervals agree within Monte Carlo error (V9). |
| E010 materials on Alexandria: 0.26 at 25 GPa, 0.23 at 150 GPa | recompute (matched subset): 0.263, 0.233 | VERIFIED | |
| Table 6, new row N calibration: 0.26 / 0.19 / 0.16 / 0.23 | recompute: 0.263 / 0.192 / 0.159 / 0.233 | VERIFIED | |
| Table 6, new row L calibration: 0.20 / 0.30 / 0.49 / 0.52 | recompute: 0.201 / 0.299 / 0.488 / 0.521 | VERIFIED | |
| Table 6, E010 L at 150 GPa: 0.62 | 0.6246 | VERIFIED | D17 fixed. |
| RQ1 answer: 0.30 / 0.26 (E005) / 0.18 (E010) | | VERIFIED | D8 fixed. |

### §4.3

| Claim | Source | Status | Note |
|---|---|---|---|
| 0.48 with per-element-corrected error (L2) | STEP4 BC.B.L2[150] = 0.482 | VERIFIED | D1 fixed. |
| 0.12 with \|material offset\|; 0.04 with residual | L3_offset 0.122; L3_resid 0.043 | VERIFIED; selective | The residual correlation at the other pressures is 0.16 / 0.27 / 0.16 / 0.04 / 0.27 / 0.17 (0–125 GPa). 150 GPa happens to be a minimum (V3). |
| 0.48 with \|ΔE(*P*) − ΔE(0)\|; L 0.56, N 0.29 | L4[150]: 0.484 / 0.557 / 0.287 | VERIFIED; near-tautological | Raw \|ΔE\| at 150 GPa gives 0.487 / 0.557 / 0.297. Since ΔE(0) ≪ ΔE(150), L4 ≈ \|ΔE\| (V3). |
| Lookup − *u*: 0.078 [0.056, 0.100] | v7 audit output | VERIFIED | D11 fixed. |
| ORB-v3 "−0.078 AUROC" | — | Removed | M8 fixed. |

### §4.4, Table 8 and the tail

| Claim | Source | Status | Note |
|---|---|---|---|
| ORB-v3 lanthanide +0.071 exceeds the threshold | f1only | VERIFIED | D3 fixed. |
| GBT: +0.069 [0.058, 0.079], +0.045 [0.028, 0.060], +0.056 [0.043, 0.071]; strain beyond *u* +0.17 / +0.30 / +0.10 | STEP4_nonlinear | VERIFIED | Not reported: GBT F-abs AUROC increments of *u* include zero in every class (e.g. all: +0.008 [−0.001, +0.017]). |
| Tail: 116 materials, 85 chemical systems; 0.96 [0.92, 0.99]; strain 0.51 [0.37, 0.69]; lookup 0.89 [0.81, 0.93] | tail_robustness | VERIFIED | |
| Tail: rarity 0.06 [0.01, 0.10]; δ<sub>max</sub> 0.06 [0.02, 0.12] | 0.065 [0.012, 0.098]; 0.065 [0.015, 0.119] | VERIFIED | |
| Tail: 5 eV 0.83 vs 0.42; top 5% 0.77 vs 0.11 | tail_robustness | VERIFIED | |
| Tail precision 8% | 178 / 2,184 flagged | VERIFIED | |
| Table 9, ORB-v3 "−0.02 to +0.04"; 0.46–0.53; 6 of 7 bins | r2_test per-pressure: −0.020 … +0.040 | VERIFIED | Still no interval (M9 partly open). |

### §4.4.1, Table 8b (E011)

| Claim | Source | Status | Note |
|---|---|---|---|
| 240 materials; 120 per class; one per chemical system | manifest: 240 rows, 240 chemical systems | VERIFIED | |
| All 960 relaxations completed | jsonl: no error fields | VERIFIED | |
| All four pressures converged: 78% (N), 91% (L) | recompute 0.775 / 0.908 | VERIFIED | The JSON `conv_rate` (0.875 / 0.947) is a per-row rate; the paper correctly uses the per-material figure. |
| *B*(*S*<sub>m</sub>), *B*(*u*), *G*, S1 loss 0.08 [0.04, 0.12] / 0.25 [0.18, 0.32], ρ 0.90 / 0.77 | E011 JSON | VERIFIED (all 16 cells) | |
| Combination −0.13 to +0.06 | S5 min −0.130, max +0.059 | VERIFIED | |
| Secondary S3 (collapse) and S4 (converged-only) | JSON: N 58 collapsed rows, L 22; S4 G_N +0.285, G_L −0.113 | **Omitted** | Pre-specified as reported secondaries (V4). |

### §4.5

| Claim | Source | Status | Note |
|---|---|---|---|
| S1: 0.06 → 0.20 (N); 0.49 → 0.59 (L) | E010 S1 | VERIFIED | C3.3 fixed. |
| Alignment: 0.15 → 0.18 (25 GPa); 0.80 → 0.73 (150 GPa); 11× and 2.2×; *u* 0.62 → 0.35 | alignment JSON | VERIFIED as computed | **The method and the conclusion drawn are wrong** (V1). |
| "below its Alexandria value (0.51)" | alignment JSON 0.513 (*u* at the MatPES geometry); Table 6 0.52 | DISCREPANCY (trivial) | V7. |
| Non-lanthanide "pressure trend … not [robust]" | auditor alignment | **DISCREPANCY (major)** | V2. |

### §4.6–§4.7, Table 12

| Claim | Source | Status | Note |
|---|---|---|---|
| Table 12 new rows: deviation 0.787 / 5,242 / 753 / 1,646; own features 0.845 / 9,479 / 1,607 / 3,384; ORB-v3 own features 0.762 / 490 / 235 / 490 | E004_robust_IS | VERIFIED | M7 fixed. `feat_noP` is still omitted. |
| ORB-v3 verdict "coverage criterion not met" | | VERIFIED | |
| 74.9% vs 75.4% vs 80% | v8 audit | VERIFIED | D15 fixed. |

### §5, §6 and Appendix A

| Claim | Source | Status | Note |
|---|---|---|---|
| §5.4: 17× (25 GPa), 2.5× (150 GPa) | 17.50; 2.50 | VERIFIED | D2 fixed. |
| A11: E011 protocol tagged before any relaxation; outputs committed before analysis | git: cdc9fc1 / tag 17:10:04 → manifest f364537 17:10:13 → raw ffb260f 19:36 → analysis 5722381 19:42; code unchanged since tag | VERIFIED | |
| A12: "code committed before running where results were unknown" | nonlinear: code 60e4f84 (17:24) before results b1774e9 (17:35). Tail: code and results in the same commit 1dec4da. Alignment: same commit 43d9b06 | **DISCREPANCY (minor)** | V5. |
| A13 | | VERIFIED | |

---

## 2. Remaining discrepancies, ranked by severity

### Major

**V1. The per-element offset alignment is methodologically flawed, and its conclusion is contradicted when it is done properly.** This affects §4.5 ("Per-element offset alignment"), the abstract ("disagreed structure by structure") and §5.1.

- **What the script does.** `research/audit/reference_offset_alignment.py` assigns each structure the *unweighted mean, over its distinct elements,* of per-element marginal means of the reference difference. That is not an element-additive fit. Each structure's difference is attributed in full to every element it contains, and stoichiometry is ignored.
- **The paper's own JSON shows the method adds noise.** For non-lanthanides, where the paper says the references agree, alignment *lowers* rank agreement from 0.97 to 0.66 at 150 GPa. It also raises the MAE ratio from 1.15 to 1.43, and turns *B*(*u*) at 25 GPa from −0.07 into −0.32. These non-lanthanide results are in the same file but are not reported.
- **Auditor re-analysis** (`align2.py`; post hoc, exploratory):
  - Model: per-class, stoichiometry-weighted least squares d = Σ<sub>e</sub> x<sub>e</sub> δ<sub>e</sub>(P), with ridge 10⁻³.
  - Fit on the E005 materials (test chemical systems) and applied to the E010 materials (calibration chemical systems), so it is out of sample.
  - Results by class and pressure:

| Class | P (GPa) | Out-of-sample R² of the reference difference | Rank agreement, raw → aligned | MAE ratio (WBM / Alex), raw → aligned (winsorised fit) |
|---|---|---|---|---|
| L | 25 | **0.98** | 0.15 → 0.52 | 17.5 → 3.1 |
| L | 50 | 0.70 | 0.31 → 0.44–0.65 | 10.1 → 2.9 |
| L | 100 | 0.30 | 0.65 → 0.12–0.72 | 4.6 → 2.9 |
| L | 150 | 0.25 | 0.80 → 0.21–0.72 | 2.5 → 2.0 |
| N | 25 | 0.89 | 0.69 → **0.97** | 2.1 → 1.3 |
| N | 150 | 0.18 | 0.97 → 0.90–0.99 | 1.15 → 1.12 |

- **What the re-analysis shows.**
  - At 25–50 GPa the lanthanide disagreement is **mostly a stoichiometry-weighted per-element shift**, the opposite of the v9 statement.
  - At ≥ 100 GPa most of it is not element-additive.
  - Aligned rank agreement at high pressure is unstable to outliers: least-squares and 5–95% winsorised fits differ greatly.
- **Corrected §4.5 text:**
  > "**Per-element offset alignment (post hoc).** A stoichiometry-weighted per-element × pressure offset, fitted on the E005 materials and applied to the disjoint E010 materials, explains most of the difference between references at low pressure (out-of-sample R² 0.98 for lanthanide and 0.89 for non-lanthanide compounds at 25 GPa; lanthanide MAE ratio 17.5 → ≈ 3), but only a quarter of it at 100–150 GPa (R² 0.25–0.30). The low-pressure lanthanide disagreement is therefore largely an element-level energy-zero difference between the two DFT set-ups; the high-pressure disagreement is structure-specific."
- **Corrected abstract sentence:**
  > "For lanthanide compounds the two DFT references differed mainly by per-element offsets at low pressure and structure by structure at high pressure."
- The "*u* falls from 0.62 to 0.35" sentence must be recomputed with the corrected alignment: the auditor obtains 0.37 with the winsorised fit and 0.28 with least squares at 150 GPa.

**V2. Once offsets are aligned properly, the references agree on the non-lanthanide trajectory. The RQ4 answer and the Table 10 reading of H1-N are therefore wrong in direction.**

- **Auditor values** (post hoc; evaluation bootstrapped over chemical systems with the fit held fixed, 400 resamples). *B*(*u*)(150) − *B*(*u*)(25) on the E010 materials:

| Class | Alexandria | WBM-MatPES raw (= H1-N / H1-L) | WBM-MatPES aligned (least squares) | WBM-MatPES aligned (winsorised) |
|---|---|---|---|---|
| Non-lanthanide | −0.03 [−0.09, +0.04] | +0.25 [+0.17, +0.32] | −0.03 [−0.09, +0.05] | +0.07 [0.00, +0.14] |
| Lanthanide | +0.33 [+0.26, +0.39] | +0.31 [+0.27, +0.36] | −0.10 [−0.17, −0.03] | +0.09 [+0.03, +0.14] |

- **What this means.**
  - The pre-registered H1-N "rise" is almost entirely created by element-level offsets in the WBM-MatPES labels at 25 GPa: aligned *B*(25) is +0.17 to +0.23, against raw −0.07.
  - Once those offsets are removed, the non-lanthanide trajectory is flat under both references.
  - The lanthanide rise under WBM-MatPES is not robust to alignment.
- **The E010 verdicts stand** as pre-registered statistics on raw labels. Their *interpretation* changes.
- **Corrected Table 10 reading for H1-N:**
  > "rise driven by per-element offsets in the second reference at 25 GPa; flat after alignment (post hoc)."
- **Corrected Table 10 reading for H1-L:**
  > "not robust to offset alignment (post hoc)."
- **Corrected RQ4 answer, first bullet:**
  > "For non-lanthanide compounds the comparative conclusions are robust to the reference; so is the flat 25–150 GPa trend of uncertainty once per-element offsets between references are removed (post hoc). The rise seen on raw WBM-MatPES labels reflects element-level offsets at 25 GPa."
- **Recommendation.** The authors should rerun the alignment with a stoichiometry-weighted fit, with refit-in-bootstrap intervals, committed before running, and report both classes and all pressures.

### Moderate

**V3. §4.3 "Error growth under compression, not fixed offsets" is near-tautological, and the residual result is cherry-picked by pressure.**
- At 150 GPa, ΔE(0) (~31 meV/atom) is negligible against ΔE(150) (~2 eV/atom). So |ΔE(150) − ΔE(0)| ≈ |ΔE(150)|, and 0.484 is the raw 0.487 in other words.
- The residual correlation is 0.04 at 75 and 150 GPa but 0.27 at 25 and 100 GPa.
- **Corrected text:**
  > "At 150 GPa *u*<sub>lat</sub> correlates at 0.48 with the change in error since 0 GPa — essentially the error itself, because errors at 0 GPa are small. Its correlation with the residual left after removing the pressure-wide bias and each material's mean error varies between 0.04 and 0.27 across pressures (0.04 at 150 GPa), so the decomposition does not cleanly separate offset from residual information."
- **Corrected RQ2 answer:**
  > "It carries limited and pressure-dependent information about the pressure-specific residual (Spearman 0.04–0.27)."

**V4. E011: pre-specified secondary results are omitted, and the lanthanide mechanism is asserted without support.**
- **Collapse (protocol S3).** At 150 GPa, 31 of 120 non-lanthanide materials have a model volume ratio *V*<sub>m</sub>/*V*<sub>m</sub>(0) < 0.4, with a minimum of 0.04. For lanthanides the figure is 14 of 120. DFT ratios have minima of 0.24 (N) and 0.37 (L).
- **Converged-only analysis (S4):** *G*<sub>N</sub> = +0.28, *G*<sub>L</sub> = −0.11.
- **Auditor sensitivity, excluding materials with any collapse:** *G*<sub>N</sub> = +0.31, *G*<sub>L</sub> = −0.11. The verdicts are robust, which should be said.
- **Mechanism.** "The model's own compression is unreliable for lanthanides" is supported by ρ(*S*<sub>m</sub>, *S*<sub>DFT</sub>) and by the S1 loss. It is not supported by collapse frequency, which is higher for non-lanthanides.
- **Disclosure.** The timing-test collapse disclosed in the protocol is not mentioned in the paper.
- **Status.** The protocol calls E011 "pre-registered **exploratory**", and it uses the reused test split after DFT-strain results had been seen. The abstract and the §4.4.1 heading say only "pre-registered".
- **Corrected §4.4.1 heading:** "(E011, pre-registered exploratory; reused test split)".
- **Sentence to add to §4.4.1:**
  > "Model relaxations collapsed to below 40% of the 0 GPa volume for 31 non-lanthanide and 14 lanthanide materials at 150 GPa; excluding them, or non-converged relaxations, leaves both verdicts unchanged (*G* = +0.28 to +0.31 and −0.11)."

**V5. Appendix A12 overstates pre-commitment.**
- Only the nonlinear analysis was committed before it was run.
- The tail and alignment scripts were committed together with their results.
- **Corrected text:**
  > "Post hoc, exploratory; the nonlinear analysis code was committed before running; the tail and alignment analyses were committed together with their results."

**V6. The abstract does not tag post hoc numbers, and is too long.**
- "+0.02 to +0.07" includes the post hoc GBT sensitivity.
- "96% [92%, 99%]" is post hoc.
- The abstract has 276 words.
- **Corrected text:** "(exploratory; range across linear and post hoc nonlinear models)" and "(post hoc)". Cut about 30 words, for example the methods detail.

### Minor

- **V7.** §4.5 "(0.51)" should be "(0.52, Table 6)". The JSON value uses *u* evaluated at the WBM-MatPES geometry.
- **V8.** §3.6 "*S* uses no labels" should read "*S* uses no energy labels; here it uses DFT volumes, which are reference outputs."
- **V9.** The §4.2 / Table 6 intervals (+0.025 [−0.045, +0.092]; −0.052 [−0.126, +0.016]) have no saved result file. Save the computation.
- **V10.**
  - Tail caveat: "where the two references disagree most" remains (v8 M3). Errors above 10 eV/atom cannot arise from reference disagreement.
  - Replace it with: "They are concentrated in five elements (Y and four lanthanides)."
  - Note that the tail comparator is DFT strain, not model strain.
- **V11.** §5.3 says "Two caveats apply" but lists three.
- **V12.** Table 1 has no saved full-text record. Kahle & Zipoli, Tan et al. and Podryabinkin & Shapeev are still not cited.
- **V13.**
  - The ORB-v3 within-pressure difference has no interval. The pooled value is +0.019 [+0.010, +0.027], per v8 review M9.
  - The ORB-v3 paired ΔIS has no interval.
  - `feat_noP` (MACE-MP-0 0.702) is omitted from Table 12.
- **V14.** Data availability omits the `protocol-E011` tag.
- **V15.** §4.1 still compares a signed median (+66, test) with a median absolute error (5.5, calibration). Add "corrected median signed error −0.7 meV/atom".
- **V16.** Table 3 has no row for E011 (pre-registered exploratory) or for the v9 post hoc analyses. They appear only in Appendix A.
- **V17.** The GBT F-abs AUROC increments of *u* beyond strain include zero in all classes. This is worth one clause in §4.4.

---

## 3. Resolution of v8 issues

### v8 numerical audit

| ID | Issue | v9 status |
|---|---|---|
| D1 | "Per-element offsets" mislabel | **Resolved** (new heading; 0.48 for L2 reported). The replacement interpretation has its own problem (V3). |
| D2 | 7× ratio | **Resolved** (17× / 2.5×). |
| D3 | ORB-v3 "no information" | **Resolved**. |
| D4 | Non-lanthanide above 25 GPa, no interval | **Resolved**. |
| D5 | Strain claim reverses for lanthanides | **Resolved** (via E011 and S2). |
| D6 | 54.7% vs 55.2% | **Resolved**. |
| D7 | −0.01 → −0.005 | **Resolved**. |
| D8 | "below 0.19" | **Resolved**. |
| D9 | 1.6% → 1.5% | **Resolved**. |
| D10 | ORB-v3 offset statistics | **Partly**: splits named, statistics still mixed (V15). |
| D11 | Unsaved interval | **Resolved**. |
| D12 | Split for median ΔE | **Resolved**. |
| D13 | Table 3 RQ | **Resolved**. |
| D14 | A6 | **Resolved**. |
| D15 | Selective DFT comparator | **Resolved**. |
| D16 | Wording and scope (five sub-items) | **Resolved**. |
| D17 | 0.63 → 0.62 | **Resolved**. |

### v8 independent review

| ID | Issue | v9 status |
|---|---|---|
| C1 | DFT-volume strain | **Partly resolved.** E011 (pre-registered, 240 materials, MACE-MP-0 only) tests model strain; "needs no labels" is removed and claims are split by chemistry. Table 8, the tail and ORB-v3 were not repeated with model strain. Errors are still at the DFT geometry. |
| C2 | ORB-v3 claims | **Resolved**, except that no suppressor check was done ("unexplained"). |
| C3 | Reference robustness | **Partly resolved.** Calibration trajectory, S1 and the RQ4 rewrite are done. The alignment was attempted with a flawed method and reaches a wrong conclusion (V1, V2). Alexandria settings and the Ln PAW f-treatment are still not stated. |
| M1 | Mixed statistics, dip | **Mostly resolved.** The 25 GPa dip is still unexplained. |
| M2 | Definitions | **Mostly resolved.** "Frozen baseline" is still undefined. |
| M3 | Tail | **Mostly resolved** (effective n, CIs, comparators, thresholds, precision). Paired difference, Y sensitivity and the abstract tag are missing; the reference caveat is retained (V10). |
| M4 | Linear model | **Partly resolved.** GBT added. The fit is still not refitted within the bootstrap, and no Monte Carlo SE is given. |
| M5 | At-threshold increment and forking path | **Partly resolved.** Both feature sets are reported. There is no operational meaning for 0.05, and "only exactly" persists. |
| M6 | Composition R² by construction | **Partly resolved.** Disclosed as in-sample and built in. No out-of-sample R² and no element-normalised *u*. |
| M7 | E004 own-uncertainty rows | **Mostly resolved.** `feat_noP`, the paired ORB-v3 ΔIS and the MatterSim overlap caveat for the recipe are missing. |
| M8 | −0.078 | **Resolved**. |
| M9 | ORB-v3 within-pressure | **Partly resolved** (range, no CI). |
| M10 | Status tags in abstract | **Partly resolved** (V6); the number of exploratory tests is still not given. |
| M11 | Title, generality | **Partly resolved.** Retitled to two models. Metallicity and hull-distance statistics are absent. |
| M12 | Literature | **Partly resolved.** Refs 22–24 added; Table 1 is unverifiable (V12). |

**Tally (29 items):**
- 19 resolved or mostly resolved;
- 10 partly resolved;
- 0 fully unresolved.

**New issues introduced in v9:** V1 and V2 (major), V3–V6 (moderate).

---

## 4. Evidential labels and E011 compliance

- **E011 was run per protocol.**
  - Tag `protocol-E011` was created at 17:10:04, before the manifest (17:10:13), the raw outputs (19:36) and the single analysis (19:42).
  - `pbu/e011_model_strain.py` is byte-identical to the tagged version.
  - Sample, seeds, optimiser, resample count, Bonferroni α and the verdict rule all match.
  - Deviations: none found. The only gap is that the pre-specified secondaries S3 and S4 are not reported (V4).
- **Labels.**
  - E011 should carry "pre-registered exploratory" in the abstract and in §4.4.1 (V4).
  - A12 overstates pre-commitment (V5).
  - The GBT range and the tail are post hoc but untagged in the abstract (V6).
  - The E010 labels are accurate.
- **Abstract against body.**
  - Numerically consistent.
  - The interpretive sentence on lanthanide reference disagreement is contradicted (V1).
  - The "unreliable compression" mechanism is overstated (V4).

---

## 5. Recommendation and venue

**Recommendation: major revision, narrow in scope.**
- v9 fixes all 17 v8 numerical discrepancies, essentially or fully. It closes C2 and M8, and it adds a properly pre-registered, correctly executed E011, whose 16 cells all verify. Numerical hygiene is now high: about 120 new or changed values checked, with no wrong sample sizes and no mis-transcribed table cells.
- The revision is still "major" because one new analysis, the offset alignment, is methodologically wrong. Its conclusion appears in the abstract and in the RQ4 interpretation, and a correct version reverses part of the reading:
  - low-pressure lanthanide disagreement is mostly element-additive;
  - the non-lanthanide "rise" on WBM-MatPES is an offset artefact.
- The fix is cheap: about one day of re-analysis plus text. After V1–V6 the paper would be at minor revision.
- The corrected result also *strengthens* the paper's non-lanthanide robustness claim.

**Venue.**
- **After the fixes:** a solid evaluation or benchmark paper for *Machine Learning: Science and Technology*, *Digital Discovery* or *J. Phys.: Materials*.
- **npj Computational Materials** remains a stretch. E011 is one model and 240 materials, with errors still at DFT geometries. Strain beats uncertainty only for non-lanthanides, and there is no third model with native UQ.
- **High-impact general venues:** not supported.
- **Score:** v9 as written, about 7.5/10. With V1–V6 fixed, about 8.5/10. Reaching ≥ 9.5 would need model-geometry errors and a third UQ-bearing model.
