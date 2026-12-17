# Response to the v9 audit (research/V9_AUDIT.md)
Final v9 is commit 05bb754. Each item was recomputed or checked before it was changed.

| Item | Action |
|---|---|
| V1 alignment flawed | **Confirmed.** Redone with stoichiometry weighting, fitted out of sample (`research/audit/reference_offset_alignment_v2.py`; committed before running). The Huber fit generalises (R² 0.87–0.98 at 25 GPa); OLS fails at ≥ 75 GPa (negative R²). The v1 result is kept in the supplement and labelled superseded (S14.4 → S14.5). §4.5, abstract, contribution 3, §5.1, §5.4 and §6 rewritten. |
| V2 non-lanthanide rise is an offset artefact | **Confirmed with the robust fit:** aligned H1-N −0.05 [−0.12, +0.02] vs raw +0.25. The E010 verdict is kept as computed; its reading is changed. **Lanthanide:** the auditor's claim that the rise does not survive alignment holds only for OLS (+0.03). With the robust fit it survives (+0.25 [+0.20, +0.31]). Both fits are reported, and the dependence on the fit is stated. |
| V3 tautology / residual cherry-picking | **Confirmed** (residual B 0.04–0.27 by pressure). §4.3 and the RQ2 answer rewritten. |
| V4 E011 secondary results omitted | **Confirmed** (excluding collapsed materials gives +0.312 / −0.106; converged-only +0.285 / −0.113). Collapses, robustness and the timing-test disclosure added. Heading now says "pre-registered exploratory; reused test split". |
| V5 A12 overstated | Fixed. |
| V6 abstract | Post hoc numbers tagged; 258 words. |
| V7 0.51 vs 0.52 | Paragraph replaced. It now uses 0.52 (Alexandria, Table 6) and 0.57 (aligned). |
| V8 "no labels" | Fixed. |
| V9 unsaved intervals | `research/audit/nonlanthanide_trend_ci.py` → `research/results/nonlanthanide_trend_ci.json`; reproduces the text exactly. |
| V10 tail caveat | Fixed ("five elements"; DFT-strain comparator stated). |
| V11 "two caveats" | Fixed ("three"). |
| V12 Table 1 record; missing citations | `research/TABLE1_FULLTEXT_NOTES.md`; Kahle & Zipoli, Tan et al., and Podryabinkin & Shapeev added after web verification. |
| V13 ORB interval; feat_noP row; paired ΔIS | All added; paired ΔIS from `research/audit/e004_paired_is.py` (ORB-v3 vs nearest pressure −9 [−22, +4]). |
| V14 tag in data availability | Added. |
| V15 metric mismatch | Reworded (median absolute vs median signed, splits named). |
| V16 Table 3 rows | Rows added for E011 and the post hoc analyses. |
| V17 GBT AUROC CIs include 0 | **Confirmed** (A [−0.001, 0.017], N [−0.003, 0.024], L [−0.015, 0.022]); clause added. |

**Not independently re-audited.** The fixes above, in particular the robust-alignment conclusions, have not had a separate auditor. That is recommended before submission.

## Response to the re-audit (research/V9_REAUDIT.md)
All items were applied after checking them myself.

- **R2:** the E011 lanthanide sensitivity was recomputed. Excluding collapsed materials gives −0.106 [−0.236, +0.020]; converged-only gives −0.113 [−0.240, +0.021]. Both are inconclusive, so the claim was corrected everywhere, including the abstract.
- **R1:** the median-based R² and estimator sensitivity were re-run into the record: `research/audit/alignment_estimator_sensitivity.py` → `research/results/alignment_estimator_sensitivity.json`. The ranges in the text match it. One rounding fix: the squared-error R² bound is ≤ 0.08, not ≤ 0.07.
- **R3–R13:** applied as specified. The figure-15 legend now reads "no energy labels; DFT volumes".
