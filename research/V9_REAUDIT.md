# V9 re-audit: changes made in response to the v9 audit

**Scope.** Only the changes from `f084a5b` (v9 as audited) to the current `paper/manuscript_v9.md` (05bb754, d002ec4, 71166a3), plus `research/V9_AUDIT_RESPONSE.md` and `paper/supplementary_v9.md` S14. No existing file was edited.

**Recomputation.** Read-only scripts are in `/private/tmp/claude-501/s/448233387458/scratchpad/v9reaudit/`:
- `align_check.py` reproduces the v2 alignment and adds a median-based out-of-sample R², estimator sensitivity (Huber ε = 1.35 / 2 / 3, least absolute deviation, 5–95% winsorised least squares, a 25 GPa fit applied at every pressure) → `align_check.json`.
- `align_boot.py` runs per-class fits and a 200-resample refit-in-bootstrap. The fit is refitted on resampled E005 chemical systems, and evaluation uses resampled E010 chemical systems.
- `e011_check.py` checks the E011 collapse, exclusion and convergence numbers, with 2,000-resample CIs.

Provenance: `reference_offset_alignment_v2.py` was committed (580caf3) before its JSON (26abc57) and is unchanged since. It fits both OLS and Huber and names neither as primary.

---

## 1. Verification table

| Location | Claim | Source / recomputation | Status |
|---|---|---|---|
| §4.5 alignment | Agreement after Huber alignment: N 0.97–0.98; L 0.61 (25) – 0.92 (150); L raw 0.15–0.80 | v2 JSON: N 0.974–0.984; L 0.612 → 0.923; raw 0.146–0.804 | ✓ |
| §4.5 | Remaining L error ratio 2.0–3.0× | 2.03, 2.75, 2.53, 3.02, 2.42, 2.08 | ✓ |
| §4.5, §4.2, Table 10 | N aligned *B*(150) − *B*(25) = −0.05 [−0.12, +0.02] | −0.049 [−0.119, +0.017]. Refit-in-bootstrap gives [−0.121, +0.024] | ✓ (also robust to refitting) |
| §4.5 | "Alexandria: −0.03 [−0.10, +0.04]" (N, E010 materials) | −0.0246 [−0.097, +0.044] | ✗ rounding: **−0.02** |
| §4.5, §4.2, Table 10 | L aligned +0.25 [+0.20, +0.31]; Alexandria +0.33 [+0.27, +0.39] | +0.253 [+0.198, +0.311]; +0.327 [+0.266, +0.393]. Refit-in-bootstrap gives [+0.203, +0.306] | ✓ |
| §4.5 | OLS L: +0.03 [−0.04, +0.10] | +0.027 [−0.035, +0.095] | ✗ rounding: **+0.09** |
| §4.5 | "u ranks L errors at 0.57 aligned vs 0.52 Alexandria" at 150 GPa | 0.573 aligned; 0.513 for Alexandria labels with the same *u* (WBM geometry); 0.52 is Table 6 (*u* at Alexandria geometry) | ~ mixed sources (minor) |
| §4.5 | "Huber generalised well; OLS did not at ≥ 75 GPa (negative out-of-sample R²)" | Squared-error R², Huber: L 0.29 / 0.07 / 0.04 / 0.02 at 75–150 GPa; N 0.12 at 150. OLS has negative R² **only for N**. For L, OLS R² (0.40 / 0.26 / 0.23 / 0.22) is *higher* than Huber's | ✗ unsupported by the metric cited (see R1) |
| (re-audit) | Median-based out-of-sample R² (1 − median\|resid\| / median\|d − median d\|) | Huber: L 0.94, 0.91, 0.86, 0.80, 0.78, 0.73; N 0.85 → 0.37. OLS: L 0.92 → **−0.71**; N 0.52 → **−32** | Huber clearly better for the typical structure in both classes |
| (re-audit) | L aligned H1 by estimator | Huber ε1.35 +0.25; ε2 +0.23; ε3 +0.21; LAD +0.26; winsorised pooled +0.25; Huber per class +0.19; 25 GPa fit at all P +0.31; auditor's winsorised per class +0.09; **OLS pooled +0.03; OLS per class −0.10** | Rise survives every outlier-resistant fit (+0.09 to +0.31); disappears only under least squares |
| (re-audit) | N aligned H1 by estimator | −0.03 to −0.06 for Huber ε1.35, LAD, winsorised, per-class Huber, 25 GPa fit; −0.14 / −0.22 for Huber ε2 / ε3; −0.35 OLS pooled; +0.07 auditor's winsorised | Raw +0.25 rise vanishes under **every** alignment; "flat" holds for the best-fitting variants |
| §4.5 / §5.4 / contribution 3 / RQ4 | "differ mainly by per-element offsets" | True for the typical structure (median-based R² 0.73–0.94 for L). False for variance at ≥ 100 GPa (squared R² ≤ 0.07 for L), which is dominated by catastrophic errors | ~ needs qualifier |
| §5.4 | Raw L agreement 0.15; 17× error ratio; aligned 0.61–0.92 | 0.146; 17.5; 0.61–0.92 | ✓ |
| §4.4.1 | 31 N / 14 L materials < 40% of the 0 GPa volume at 150 GPa; minimum 4%; DFT minima 24% / 37% | 31, 14; 0.041; 0.242, 0.368 | ✓ |
| §4.4.1 | Excluding collapsed or non-converged relaxations "leaves both verdicts unchanged (*G* = +0.28 to +0.31 and −0.11)" | Point estimates: N +0.312 / +0.285 ✓; L −0.106 / −0.113 ✓. **95% CIs: N [+0.09, +0.53] / [+0.10, +0.47]; L [−0.24, +0.02] / [−0.24, +0.02]** | ✗ the L verdict does **not** survive: it becomes inconclusive under the protocol's α = 0.025 one-sided rule (R2) |
| §4.4.1 | L ρ(*S*<sub>m</sub>, *S*<sub>DFT</sub>) = 0.77; loss 0.25 | 0.767; 0.247 | ✓ |
| §4.3 / RQ2 (V3) | Residual correlation 0.04–0.27; offset 0.12; 0.48 is essentially the error | Matches the audit's recomputation | ✓ |
| §4.4 (V17) | GBT F-abs AUROC increments include 0 | A [−0.001, 0.017], N [−0.003, 0.024], L [−0.015, 0.022] (`STEP4_nonlinear.json`) | ✓ |
| §4.2 / Table 6 (V9) | +0.025 [−0.045, +0.092]; −0.052 [−0.126, +0.016] | `nonlanthanide_trend_ci.json` | ✓ |
| §4.7 (V13) | ORB-v3 pooled within-bin +0.019 [+0.010, +0.027] | `STEP4_information_content.json` | ✓ |
| §4.6, Table 12 (V13) | feat_noP 0.702, IS 10,372; ORB paired ΔIS −9 [−22, +4]; MACE −5,202 [−6,671, −4,028] and −1,434 [−2,009, −957] | `E004_extrap_final.json`, `e004_paired_is.json` (71166a3) | ✓ (median IS and excl. > 10 eV columns not re-derived) |
| Abstract (V6) | 258 words; post hoc tags | 256 words by `wc`; tags present | ✓ |
| A12 (V5) | "alignment analyses were committed together with their results" | True of v1; **v2** was committed before running (580caf3), after the auditor's numbers. Choosing Huber as primary came after both fits were seen | ✗ now inaccurate in the other direction (R4) |

---

## 2. Remaining issues, ranked

### Major

**R1. The paper's stated reason for preferring Huber is contradicted by its own metric. The defensible reason is not reported.**

- §4.5 says the Huber fit "generalised well" and OLS "did not at ≥ 75 GPa (negative out-of-sample R²)".
- In S14.5 the negative R² applies only to non-lanthanides. For lanthanides, OLS has the higher squared-error R² at every pressure from 50 GPa (e.g. 0.22 vs 0.02 at 150 GPa).
- A referee reading S14.5 will see that the fit which rescues the lanthanide conclusion is the one with *lower* reported R² for lanthanides.
- Huber is in fact the better choice, but for a reason the paper does not give:
  - squared-error R² is dominated by the catastrophic tail;
  - on a median-based out-of-sample R², Huber explains 0.73–0.94 of the lanthanide difference and OLS goes negative at ≥ 100 GPa (−0.71 at 150);
  - OLS also *lowers* lanthanide rank agreement (0.65 → 0.31 at 100 GPa), which an offset correction should not do;
  - every other outlier-resistant fit tested gives the same qualitative result.
- Neither fit was designated primary before running.

Replace the §4.5 sentence "A robust (Huber) fit generalised well; ordinary least squares did not at ≥ 75 GPa (negative out-of-sample R², driven by catastrophic errors), and an earlier unweighted version (v9 draft) was wrong." with:

> "Both a least-squares and a robust (Huber) fit were specified in the committed script; neither was designated primary before running. We report the Huber fit as primary because the reference difference is heavy-tailed: on a median-based out-of-sample R², the Huber fit explains 0.73–0.94 of the lanthanide and 0.37–0.85 of the non-lanthanide difference, while the least-squares fit is driven by catastrophic errors (median-based R² below zero at ≥ 100 GPa in both classes) and lowers lanthanide rank agreement. Squared-error R² is low for both fits at high pressure (Huber ≤ 0.07 for lanthanides at ≥ 100 GPa), so the catastrophic tail is not element-additive. An earlier unweighted version (v9 draft) was wrong."

Add to Supplementary S14.5 a robust-R² row and the estimator-sensitivity table (values in §1 above).

**R2. E011: "leaves both verdicts unchanged" is false for lanthanides.**

- Excluding collapsed materials, *G*<sub>L</sub> = −0.106 [−0.236, +0.020].
- Converged-only, *G*<sub>L</sub> = −0.113 [−0.240, +0.021].
- Under the protocol's decision rule (α = 0.025 one-sided), both are inconclusive. Only the sign is unchanged.
- Non-lanthanide results remain significant: +0.312 [+0.088, +0.533] and +0.285 [+0.096, +0.465].
- This also weakens the headline "uncertainty was better for lanthanide compounds (+0.17 [+0.04, +0.31])". That result now rests partly on 14 collapsed lanthanide materials.

Replace the sentence in §4.4.1 with:

> "Excluding these materials, or non-converged relaxations, leaves the non-lanthanide verdict unchanged (*G* = +0.31 [+0.09, +0.53] and +0.29 [+0.10, +0.47]); for lanthanide compounds the sign is unchanged but the interval then includes zero (*G* = −0.11 [−0.24, +0.02] in both cases), so the lanthanide verdict depends partly on materials whose model relaxation collapsed or did not converge."

Also change:
- the abstract's E011 sentence to "…but uncertainty was better for lanthanide compounds (+0.17 [+0.04, +0.31]; not robust to excluding collapsed relaxations)";
- §5.1 "Uncertainty is the better warning for lanthanide compounds, where the model's own compression is unreliable." to "Uncertainty is the better warning for lanthanide compounds in the pre-registered test, where the model's own strain agrees less with DFT strain; this result weakens to an inconclusive interval when collapsed or non-converged relaxations are excluded."

**R3. The dependence of the lanthanide conclusion on the alignment method is stated only in §4.5 and §5.4. Contribution 3, the RQ1 and RQ4 answers, §5.1 and §6 state it without qualification.**

- Raw labels show a lanthanide rise under both references, and the pre-registered H1-L is established.
- Raw labels also gave an established, and spurious, non-lanthanide rise. So the lanthanide "rise under both references" counts as reference-robust only after alignment.
- After alignment the rise is estimator-dependent: +0.09 to +0.31 for outlier-resistant fits, +0.03 / −0.10 for least squares.

Exact replacements:
- **Contribution 3:** "…After robust alignment the references agree for the typical structure, and the lanthanide rise in uncertainty ranking persists under every outlier-resistant fit we tried, though not under least squares (RQ4)."
- **RQ1 answer, first bullet:** "…For non-lanthanide compounds it is flat once reference offsets are accounted for; for lanthanide compounds it rises under both references, and this survives robust offset alignment (+0.25 [+0.20, +0.31]) but not least-squares alignment (post hoc)."
- **RQ4 answer, second bullet:** "After robust alignment, the conclusions agree under both references: weak, flat ranking for non-lanthanide compounds; rising, moderate ranking for lanthanide compounds. The non-lanthanide conclusion holds under every alignment we tried; the lanthanide one requires an outlier-resistant fit. A structure-specific remainder (rank agreement 0.61 at 25 GPa, error ratio 2–3×) and the catastrophic tail are not explained by per-element offsets."
- **§5.1 Reference dependence:** "The two DFT references differ mainly by per-element offsets for the typical structure. Raw, these offsets create a spurious non-lanthanide trend; after robust alignment the ranking conclusions agree, the lanthanide one only under outlier-resistant fits."
- **§6 Lanthanide bullet:** "Uncertainty is the better label-free warning in the pre-registered test, though not robustly (Section 4.4.1); its ranking rises with pressure under both references after robust offset alignment (post hoc)."

### Moderate

**R4. Appendix A12 now misstates the provenance of the corrected alignment, and no row records the Huber choice.**

- Replace the A12 status cell with: "Post hoc, exploratory; the nonlinear and corrected (stoichiometry-weighted) alignment code was committed before running, the latter after the auditor's alignment results were known; the tail analysis and the first, superseded alignment were committed together with their results. Huber was chosen as the primary alignment fit after both fits were seen."
- Add a row: "A14 | v9 draft alignment (unweighted per-element means) wrong; replaced by a stoichiometry-weighted fit | Corrected; superseded version kept in S14.4 | E010 H1-N reinterpreted as an offset artefact; lanthanide alignment result estimator-dependent."

**R5. "Most of the difference is a per-element offset" needs the typical-structure qualifier wherever it appears** (§4.5 Agreement bullet, §5.4, contribution 3, RQ4, §5.1). At ≥ 100 GPa the variance of the lanthanide reference difference is not element-additive (squared R² ≤ 0.07). In §5.4, write "Most of the difference for the typical structure is a per-element offset…".

**R6. Leftover non-lanthanide inconsistency in Table 10 and §4.5.**

- Table 10 H2-N reads "references agree; interpretable", and §4.5 is headed "Non-lanthanide compounds (references agree)".
- The same section now says non-lanthanide 25 GPa offsets (raw agreement 0.69, error ratio 2.1×) were enough to create a spurious established rise. The Alexandria-fitted lookup carries those offsets too.
- Change the H2-N reading to "references agree after offset alignment; the lookup carries Alexandria offsets, smaller than for lanthanides".
- Change the heading to "Non-lanthanide compounds (references agree closely after offset alignment)".

### Minor

- **R7.** §4.5 "(Alexandria: −0.03 [−0.10, +0.04])" → "(Alexandria: −0.02 [−0.10, +0.04])". "(+0.03 [−0.04, +0.10])" → "(+0.03 [−0.04, +0.09])". The supplement prints the exact values.
- **R8.** §4.5 "Lanthanide ranking": 0.57 (u at the WBM-MatPES geometry) is compared with 0.52 (Table 6, u at the Alexandria geometry). Like for like, it is 0.57 vs 0.51. Write "0.57 on aligned WBM-MatPES labels and 0.51 on Alexandria labels for the same structures and scores (0.52 in Table 6, with *u* at the Alexandria geometry)".
- **R9.** §4.3 still says "**Compression strain** (no labels)" → "(no energy labels)" (V8 residual).
- **R10.** Supplement S12 summary item 2 still says *u* misses the residual "(Spearman ≈ 0.04 at 150 GPa)", and S12·B–C says "u tracks the per-element offset component". Both are inconsistent with the corrected §4.3 (0.04–0.27; "not merely element identity"). Add "(0.04–0.27 across pressures; see main text §4.3)".
- **R11.** §4.2 "A post hoc analysis shows it is an artefact" → "A post hoc analysis indicates it is an artefact". Acceptable as is, because the result holds under every alignment, but "indicates" matches the post hoc status.
- **R12.** §3.6 now states DFT-volume use twice (the new sentence and the old sub-bullet "In this benchmark it is computed from DFT volumes"). Drop the sub-bullet.
- **R13.** The v2 bootstrap holds the fit fixed. The refit-in-bootstrap intervals in this re-audit are essentially identical (N [−0.121, +0.024], L [+0.203, +0.306]), so no change is needed beyond one sentence in S14.5: "Intervals refitting the alignment in each resample are essentially identical."

---

## 3. Status of V1–V17

| Item | Status |
|---|---|
| V1 alignment method | **Resolved in method** (stoichiometry-weighted, out of sample, pre-committed code). Justification text wrong (R1); qualifier needed (R5) |
| V2 non-lanthanide artefact / lanthanide robustness | **Resolved for N** (holds under every fit). **Partly resolved for L**: dependence stated in §4.5/§5.4, but not carried into contribution 3, RQ1, RQ4, §5.1 or §6 (R3) |
| V3 | Resolved in the main text; supplement S12 residual (R10) |
| V4 | **Partly resolved.** Collapses and timing test disclosed. The robustness claim is wrong for L (R2). Mechanism softened in §4.4.1 but not in §5.1 |
| V5 | Superseded: A12 now inaccurate for the v2 alignment (R4) |
| V6 | Resolved (256 words; tags) |
| V7 | Resolved, with a mixed-geometry comparison (R8) |
| V8 | Resolved in §3.6; residual in §4.3 (R9) |
| V9, V10, V11, V12, V14, V15, V16, V17 | Resolved (V12 references not re-verified bibliographically in this re-audit) |
| V13 | Resolved (71166a3) |

---

## 4. Verdict

The response to the v9 audit is substantive and mostly correct. The corrected alignment is methodologically sound: stoichiometry-weighted, fitted out of sample, code committed before running. Every number it reports reproduces, and refitting the alignment inside the bootstrap leaves the intervals unchanged. The re-interpretation of the pre-registered non-lanthanide rise as an offset artefact is robust under every alignment variant tested. Huber is a defensible primary fit: under any outlier-resistant estimator, the lanthanide rise survives alignment (+0.09 to +0.31), and least squares fails on median-based fit and degrades rank agreement. But the paper defends Huber with a squared-error R² that favours OLS for lanthanides. It also states that the lanthanide conclusion depends on the fit only in §4.5 and §5.4, while contribution 3, the RQ1/RQ4 answers, §5.1 and §6 state it unconditionally. The most consequential new error is in E011. The added claim that excluding collapsed or non-converged relaxations "leaves both verdicts unchanged" is false for lanthanides: the interval then includes zero. That weakens the paper's one positive practical finding for uncertainty, and the abstract must say so. With R1–R4 applied (text only; no new analyses beyond those reported here), v9 is fit for submission as a carefully qualified, largely negative benchmark. Without them, a referee checking S14.5 or rerunning E011's secondary analyses would find claims that overstate the evidence.
