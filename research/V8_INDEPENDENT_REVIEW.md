# Independent referee report: manuscript v8

**Manuscript.** `paper/manuscript_v8.md` (rendered `paper/paper_v8.pdf`; supplement `paper/supplementary_v8.md`), "What Do Uncertainty Estimates of Universal Interatomic Potentials Capture Under Compression? Composition, Strain and Catastrophic Failures Under Two DFT References".
**Reviewer stance.** Independent referee for a specialised computational-materials / ML-for-science journal (npj Computational Materials, Digital Discovery, MLST).
**Material consulted.** Manuscript and supplement v8; figures in `paper/figures/`; `research/STEP3_CENTRAL_CLAIM_REASSESSMENT.md`, `STEP4_RESULTS.md`, `STEP5_COHERENCE_DECISION.md`, `E007_RESULTS.md`, `E007_CLAIM_ASSESSMENT.md`, `V7_PUBLICATION_READINESS.md`; spot checks against `research/results/E001_chemprior.json`, `E004_extrap_final.json`, `research/protocols/protocol-E007.md` and `pbu/e010_confirm.py`.
**Not done.** I could not render the PDF (no PDF rasteriser on this machine), so layout was judged from the Markdown and the PNG figures. I did not re-run any analysis.

---

## 1. Summary of the submission

The paper evaluates the native uncertainty of two universal MLIPs on the Alexandria high-pressure benchmark: MACE-MP-0 (latent distance *u*<sub>lat</sub> and probe-head variance) and ORB-v3 (force-confidence head). The benchmark has 64,085 structures, 0–150 GPa, ≤ 6 atoms per cell. Splits are chemical-system-disjoint. A second DFT reference (WBM-MatPES, 25–150 GPa) is used for an exploratory analysis (E005) and for a pre-registered, hypothesis-informed replication (E010).

The paper has been reframed since v7. It no longer asks whether uncertainty "goes blind". It now asks what uncertainty captures and what it adds to signals a user already has. Main claims:

1. MACE-MP-0's *u*<sub>lat</sub> keeps its ranking ability above 25 GPa in both chemistry classes and under both references. For non-lanthanide compounds there is a step down between 0 and 25 GPa.
2. Composition explains about half of the variance of *u*<sub>lat</sub>, and *u*<sub>lat</sub> tracks per-element offsets rather than structure-specific residuals.
3. Compression strain 1 − *V*(*P*)/*V*(0) ranks errors better than *u*<sub>lat</sub>. *u*<sub>lat</sub> adds about +0.05 Spearman beyond strain (non-lanthanide; exactly at the pre-set threshold) and +0.02 (lanthanide). Strain adds +0.15 beyond *u*<sub>lat</sub>.
4. *u*<sub>lat</sub>'s distinct value is in the tail: its top decile holds 96% of errors above 10 eV/atom, against 51% for strain.
5. ORB-v3's head carries no energy-error information.
6. For lanthanide compounds the two references disagree, so model error and reference error cannot be separated.
7. Calibration must be done per pressure and per reference.

The paper is unusually transparent about its evidence. It has a status table (Table 3), a deviation appendix, sealed raw outputs, an independently re-implemented check of the replication, and negative results reported prominently. The reframing is honest and mostly well executed. Most of the v7 critical issues are resolved.

The remaining problems are of three kinds:
- The headline practical comparison (strain against uncertainty) uses a form of strain that is not available in deployment.
- Several summary statements are stronger than the paper's own tables: ORB-v3 "no information", non-lanthanide "reference-robust", and the tail as uncertainty's "distinct" value.
- Some v7 issues persist, including one number the v7 audit identified as a combiner artefact.

## 2. Recommendation: **major revision**

**Justification.**

- **The most-cited new finding is not yet a practical finding.** "Strain alone ranked errors better" is computed from DFT-relaxed volumes, with errors evaluated at DFT geometries. In this setting strain is close to a mechanical predictor of a systematic equation-of-state error: MACE-MP-0 is too stiff, so its fixed-geometry energy error grows roughly with strain². Strain computed from the model's own relaxation is cheap to compute on ≤ 6-atom cells but was not computed. The abstract nevertheless states it "needs no labels", and the conclusion and recommendations rest on it. A cheap experiment would settle this, which is why I recommend revision rather than reject.
- **Internal contradictions.**
  - By the paper's own pre-set criterion, ORB-v3's head adds a meaningful increment beyond strain in lanthanide compounds: +0.071 [0.055, 0.089] Spearman and +0.049 AUROC. That is larger than MACE-MP-0's +0.024. Yet the abstract, RQ3 answer and conclusion say it "carries no energy-error information" or "adds nothing".
  - The ORB "−0.078 AUROC" number that the v7 audit diagnosed as an equal-weight rank-average artefact (v7 M5) is still printed in §4.3. The fitted-logistic result in `E001_chemprior.json` shows a change of about 0.0003.
- **"Robust to the reference" overstates the evidence for non-lanthanides.** For the E010 materials on Alexandria, non-lanthanide *B* goes 0.26 → 0.21 from 25 to 150 GPa (protocol-E007 §7). On MatPES it goes −0.07 → 0.18. *B*(25) has the opposite sign under the two references. What transfers is the ordering of baselines (strain > lookup > *u*), not the trajectory of *u*.
- **The lanthanide reference disagreement is asserted but not decomposed.** The labels are raw total enthalpies from two codes' settings, with different PAW setups, *U* and corrections (`pbu/e010_confirm.py`: `e = |H_pred − H_dft|/N`). Per-element constant energy offsets, and f-in-core versus f-in-valence PAWs for Ln, could produce much of the "disagreement". The pre-specified pressure-differenced secondary analysis S1, which removes such offsets, is not reported in the main text.

**Why not reject.**
- The data handling, splitting, pre-registration discipline and disclosure are well above the field norm.
- The core descriptive results are traced and reproduced: within-pressure ranking, ORB-v3's chance-level energy ranking, pooled versus per-pressure coverage, and E010.
- The paper's central message is useful and, with the fixes below, defensible: "not blind" is uninformative under a monotone shift, and uncertainty must be benchmarked against label-free descriptors of the shift.

**Why not minor.** Items C1–C3 below change what the abstract and conclusion may say. C1 needs new computation, though cheap.

---

## 3. Issues

Severity: **Critical** means it must be fixed before the headline claims can stand. **Major** means it affects a stated claim or a key analysis. **Minor** covers presentation, precision and consistency.

### Critical

**C1. Strain is computed from DFT volumes, and the evaluation uses DFT geometries. The "label-free" comparison is therefore not deployable as tested.**
- **Where.** Abstract ("compression strain, which needs no labels"), §3.6, §4.3, §4.4, Table 8, Fig. 4–5, §5.1–5.3, §6 recommendations.
- **Problem.**
  - *S* = 1 − *V*<sub>DFT</sub>(*P*)/*V*<sub>DFT</sub>(0) uses two DFT relaxations, which are outputs of the reference calculation.
  - At a fixed DFT geometry, MACE-MP-0's energy error under compression is dominated by its too-stiff equation of state (Table 4; median +426 meV/atom at 150 GPa). The error is then nearly a deterministic function of how far the DFT volume sits from equilibrium, and of the material's compressibility. Strain measured this way is close to an oracle for that systematic component.
  - In deployment, the user has *V*<sub>model</sub>(*P*) and *V*<sub>model</sub>(0). The error of interest is the enthalpy error at the model-relaxed geometry, or the DFT enthalpy of the model-relaxed structure.
  - §5.6 discloses this. But the abstract, the RQ3 answer and the recommendations treat strain as an available signal.
- **Fix.**
  1. Relax the test structures (or a stratified random subset of ≥ 3,000 materials × 7 pressures) with MACE-MP-0 and ORB-v3 at each target pressure, and at 0 GPa. Compute *S*<sub>model</sub>. Cells are ≤ 6 atoms, so this is a CPU-day-scale job.
  2. Repeat Table 8, Fig. 4 and the tail table with *S*<sub>model</sub>. Use (a) the existing DFT-geometry error and (b) the error at the model-relaxed geometry, for example *H*<sub>DFT</sub>(model geometry) on a subset if single points are affordable, or at minimum the ranking of the DFT-geometry error.
  3. Until that is done, describe strain everywhere as "DFT-volume strain (an oracle-geometry descriptor)". Remove "needs no labels" from the abstract. Move "Strain alone ranked errors better" out of the abstract's findings, or qualify it explicitly.
  4. Pre-register the *S*<sub>model</sub> analysis (one paragraph, tagged) before running it. Otherwise it becomes another exploratory analysis on a reused test split.

**C2. ORB-v3's head is described as carrying "no energy-error information". The paper's own results contradict this.**
- **Where.** Abstract, §1.6(1), §4.2 ("nothing to lose"), §4.4 answer to RQ3 ("adds nothing of practical use"), §5.1, §6.
- **Evidence in the paper.**
  - Table 8: the head adds +0.071 [0.055, 0.089] Spearman beyond strain in lanthanide compounds. STEP5 also reports +0.049 AUROC, and STEP5 classifies this as "meaningful" under the pre-set rule.
  - §4.2: under the pre-declared offset-corrected label, the head's *B* drifts to −0.30 [−0.35, −0.25]. That is a non-zero, signed association.
  - §4.4 states "only the non-lanthanide increment reaches [the threshold]". That is true for MACE-MP-0 only.
- **Fix.**
  - Replace with "does not rank energy errors on its own (|*B*| ≤ 0.09)".
  - Report the lanthanide conditional increment in the abstract or RQ3 answer, with its meaningful-by-rule status. Explain it as a probable suppressor effect, with a check: partial correlations, or the sign of the head's coefficient given strain.
  - Make the §4.4 threshold sentence model-specific.
  - Note that the head was trained for force error, and that it does rank force errors (0.55–0.59). The negative energy result is therefore a statement about use outside its design target.

**C3. The robustness of non-lanthanide results to the reference (RQ4) is overstated, and the lanthanide "disagreement" is not decomposed.**
- **Where.** §4.5 answer to RQ4 ("Conclusions for non-lanthanide compounds are robust to the reference"); abstract; §5.4; Table 10, "reading" column.
- **Problems.**
  1. **Same materials, opposite trajectories.** Protocol-E007 §7 reports Alexandria calibration-split non-lanthanide *B* = 0.26 → 0.21 from 25 to 150 GPa: a slight decline, with no CI reported. For the same materials under MatPES, E010 gives −0.07 → 0.18 (+0.25). The test-chemsys analogue is 0.27 → 0.30 (Alexandria) against −0.08 → 0.26 (E005). *B*(25) changes sign between references. The manuscript shows only the test-split Alexandria curve (Table 6, Fig. 3), so the like-for-like comparison is hidden. What is robust is the ordering of signals (strain and lookup beat *u*) and the weakness of *u* (*B* ≤ 0.30). The *u* trajectory is not robust.
  2. **Labels are raw enthalpies from different settings.** `e = |H_pred − H_dft|/N` uses MatPES total energies (PBE, no *U*, no corrections, newer PAW setups) against a model trained on MP-compatible energies. A per-element constant offset between the two settings is the simplest explanation for the low signed-error agreement at 25 GPa (0.15 for Ln; 0.69 even for non-Ln) and for the 7× larger lanthanide MAE. For lanthanides, f-in-core (Ln_3) against f-in-valence PAW choices would also change compressibility, so the effect would grow with pressure. This is not "the references disagree" in an interesting physical sense. Much of it is an energy-zero choice.
  3. **The pre-specified S1 analysis is omitted.** S1, with the pressure-differenced label |*e*(*P*) − *e*(25)|, removes constant per-material offsets. It gives non-Ln +0.14 [0.09, 0.20] and Ln +0.10 [0.06, 0.14] (E007_RESULTS). It is the most direct evidence on the offset question and does not appear in the main text.
- **Fix.**
  - Report the Alexandria calibration-split non-Ln *B*(150) − *B*(25) with a CI beside H1-N. Add the calibration-split Alexandria curve to Fig. 3 (same materials as E010).
  - Rewrite the RQ4 answer: "the ordering of signals and the weakness of *u* are robust for non-lanthanides; the trajectory of *u* from 25 GPa and its starting level are not."
  - State both references' settings explicitly in §3.1 (Alexandria: PAW set, *U* values, corrections). Quantify the reference-to-reference energy difference directly: *E*<sub>Alex</sub> − *E*<sub>MatPES</sub> per atom, per element and pressure, after fitting per-element constant offsets on 25 GPa data. Report how much of the lanthanide "disagreement" remains after offset alignment, and whether the Ln PAWs differ in f-electron treatment.
  - Report S1 in Table 10 or §4.5.

### Major

**M1. The abstract and the RQ1 answer mix two different statistics.**
- The original blindness question is *B*(150) − *B*(0). E010 tests *B*(150) − *B*(25).
- 25 GPa is the minimum of the Alexandria curves for both classes (Fig. 2–4). A contrast anchored at the minimum is favourable to "rise". The E010 hypothesis was set knowing this dip. H1-N was pre-registered in the "blindness" direction, which is to the authors' credit, but the baseline choice was not neutral.
- On the primary reference the paper's own result for non-Ln from 0 GPa is "meets the blindness rule" (−0.08 [−0.15, −0.01] on test).
- **Fix.**
  - In the abstract, give the non-Ln absolute level: *B* ≤ 0.30 on Alexandria and ≤ 0.18 on MatPES.
  - Say "did not decline further above 25 GPa" rather than "did not lose its ability".
  - Explain in §4.2 why the 25 GPa dip exists. Is it small, homogeneous errors at 25 GPa, phase changes, or the ORB/MACE offset structure? Fig. S1 shows topology loss rising from 0 to 25 GPa, which may be relevant.

**M2. The blindness rule, TP subset and detector baseline are not defined in the main text.**
- Table 5 has a column "Blind: no / formally", but the rule (sign of *B*(150) − *B*(0), CI, trend criterion) appears nowhere in §3.
- "Topology-preserving subset" is defined only in S3.
- The "frozen baseline" of Table 9 is not defined.
- **Fix.** Add these three definitions to §3.7.

**M3. Tail-recall result ("distinct value in the tail"): descriptive, effectively small-n, and not tested against the obvious label-free comparators.**
- 185 events, concentrated in Y and four lanthanides. They are probably clustered by material across consecutive pressures, so the effective number of independent events is the number of distinct materials or chemical systems, which is not reported. There is no CI or paired comparison.
- The thresholds (top 10%, > 10 eV/atom) look post hoc. Precision is not reported (about 8% if roughly 2,200 structures are flagged).
- The labelled lookup gets 89%. That suggests the tail signal is largely compositional, and *u*<sub>lat</sub> is composition-heavy by construction (see M6).
- The paper's own label-free compression-novelty score δ<sub>max</sub>, which measures how far the shortest bonds sit below training distances, is the natural comparator for catastrophic collapse and is not compared. Neither is a label-free composition proxy, for example MPtrj element frequency or an "contains Y/Ln" indicator.
- Errors > 10 eV/atom cannot be produced by reference disagreement, which the paper reports at the ~eV/atom scale. The current caveat in §4.4 ("where the two references disagree most") is therefore weaker than it reads. A stronger, correct caveat is that the events concentrate in five elements.
- **Fix.**
  - Report distinct materials and chemical systems among the 185.
  - Give grouped-bootstrap CIs and paired *u* − strain recall differences.
  - Plot recall–flag-fraction curves at 5/10/20 eV/atom thresholds.
  - Add δ<sub>max</sub>, a label-free element-rarity score and *S*<sub>model</sub> (C1).
  - Report precision.
  - Label the result "exploratory, descriptive" wherever it appears, including the abstract.
  - If an element-rarity score matches *u*, rewrite §5.3.

**M4. The incremental-value model is linear in ranks. That disadvantages a score whose value lies in the tail, and the intervals are conditional.**
- Additive linear models on rank-transformed features cannot use *u*'s apparently non-linear tail information. The small increment (+0.05) and the large tail recall are then two views of the same score through different lenses. The paper does not reconcile them.
- The intervals condition on maps fitted on calibration. The bootstrap is over test chemsys only.
- The verdict hinges on 0.0504 against 0.05, so Monte Carlo and fit uncertainty matter.
- **Fix.**
  - Add a flexible comparator: gradient-boosted trees or a 2-D isotonic or GAM on (strain, *u*), fitted on calibration. Report its increment.
  - Bootstrap the fit as well: resample calibration chemsys and refit inside each replicate, or use cross-fitting.
  - State the number of resamples and the Monte Carlo SE of the point estimate.

**M5. The at-threshold increment (+0.0504 [0.036, 0.065]) and the forking path behind it.**
- The pre-specified feature set (strain + pressure mismatch) gave "Reframe" in all strata. The strain-only set, adopted after the mismatch-feature results had been seen (deviation D4.1), gave "Mixed".
- The correction is scientifically justified, because pressure mismatch at the DFT geometry is a stress-error label. But it was a post-result decision, and it moved the outcome in the direction favourable to uncertainty.
- The CI lower bound (0.036) lies below the threshold, so the data do not distinguish "meaningful" from "not meaningful".
- The 0.05 threshold has no stated practical rationale.
- **Fix.**
  - Say in the abstract and §4.4 that the increment is "indistinguishable from the pre-set threshold (interval 0.036–0.065)", not that it "reaches it".
  - Report both feature-set outcomes side by side in the main text, not only in S12 and Appendix A8.
  - Give one sentence on what a 0.05 Spearman gain means operationally, for example the change in recall at a fixed flag rate.

**M6. "Composition explains half the variance" is partly by construction.**
- *u*<sub>lat</sub> is the maximum over atoms of distances to *same-element* reference sets. The scale of these distances differs by element, from descriptor norms and reference-set density.
- An element-indicator regression will therefore explain much of *u*'s variance whatever the model's epistemic state. The R² is also in-sample, with about 85 indicators against about 3,640 structures per pressure.
- **Fix.**
  - Report out-of-sample (cross-fitted) R².
  - Add a per-element-normalised *u* (z-scored within element on the MPtrj reference) as a sensitivity analysis. If the normalised score ranks within-element residuals better, that is a constructive finding. If not, the "*u* tracks offsets, not residuals" claim is strengthened.
  - Qualify the abstract claim: the residual correlation for non-lanthanides is 0.22, not about 0.

**M7. E004 interpretation, and own-uncertainty comparators omitted (v7 Mo3 unresolved).**
- `E004_extrap_final.json` contains the own-uncertainty `feat` scale (log *u* + δ + *P*). It covers 0.845 for MACE-MP-0 and 0.762 for ORB-v3. The paper reports only the pooled isotonic *u* (0.744 / 0.669) and says "own uncertainty alone covered only 0.74 and 0.67". That understates own-uncertainty scales.
- `dev` alone covers 0.787 for MACE-MP-0, but `dev + log u + δ` covers 0.921. *u* is therefore needed for the success. That contradicts the strong reading in §4.6: "not evidence that MACE-MP-0's own uncertainty extrapolates".
- MatterSim, the main judge, was trained on Alexandria and on MD up to 1,000 GPa, so the "recipe" may not transfer to a reference the judge has not seen.
- ORB-v3 is labelled "partly supported" although it missed the coverage criterion and its paired IS advantage over nearest-bin is not significant (v7 M13).
- **Fix.**
  - Add `feat`, `feat_noP` and `dev` rows to Table 12.
  - Rephrase the interpretation: "the deviation term carries most of the scale; own uncertainty is needed to reach coverage".
  - Relabel ORB-v3 as "not supported", and report the paired ΔIS with its CI.
  - Add the training-overlap caveat to the "recipe" sentence.

**M8. The ORB "adding the head to the lookup lowers AUROC by 0.078" claim is still present (v7 M5 unresolved).**
- The v7 audit traced it to an equal-weight rank average. The fitted-logistic result in `E001_chemprior.json` (prior against prior + *u*) differs by ≤ 0.0004 at every pressure.
- The claim also conflicts with v8's own fitted-model methodology (Table 8 gives +0.022 beyond strain).
- **Fix.** Delete it, or replace it with the fitted-model result.

**M9. ORB-v3's pooled detection gain: the within-pressure difference is mislabelled (v7 Mo4 partly unresolved).**
- Table 9 says "at chance" for ORB-v3's within-pressure *C* − baseline. The audit found +0.019 [+0.010, +0.027], and Fig. 6 shows *C* above baseline at 6 of 7 pressures.
- "+0.0135 of +0.0180" is still a ratio-of-means framing with no interval.
- **Fix.**
  - Report the within-pressure difference with its CI.
  - Say that both scores are near chance in absolute terms while *C* is slightly better.
  - Report the "baseline + pressure beats *C* by 0.032" comparison, which is the cleaner pressure-tracking evidence.

**M10. Multiplicity and the status of the abstract's numbers.**
- The abstract mixes pre-registered numbers (E010) with exploratory ones on a reused test split (composition R², increments, 96% tail recall, strain), without status labels. Only the E010 numbers are flagged.
- Uncorrected exploratory analyses now number several dozen. That includes 6 model × stratum increments × 2 metrics, two feature sets, tails at multiple thresholds, and so on.
- **Fix.**
  - Tag exploratory numbers in the abstract ("exploratory:").
  - Give an approximate count of exploratory tests in §3.9.
  - In §5, state which findings would most need confirmation on new materials: strain from model relaxations, and the tail.

**M11. Generality and title.**
- The title claims results for "Universal Interatomic Potentials" and "Under Two DFT References".
- The evidence covers one model with informative uncertainty (MACE-MP-0), one with an energy-irrelevant force head, and the second reference was applied to MACE-MP-0 only.
- The dataset has ≤ 6 atoms per cell and is 55% lanthanide compounds. At 150 GPa it is about 98% metallic, with a median hull distance of 191 meV/atom (v7 Mo8, still not reported).
- **Fix.**
  - Retitle, for example: "What does uncertainty capture under compression? Composition, strain and catastrophic failures for MACE-MP-0 and ORB-v3 to 150 GPa". Avoid the double "Under".
  - Add the metallicity, hull-distance and symmetry statistics to §3.1 or the Limitations.

**M12. Positioning and missing literature.**
- Table 1 remains based on abstracts ("based on the abstracts of these works"). The v7 audit required a full-text check before novelty claims; it is still outstanding.
- The paper also omits directly relevant work. These are examples to verify and cite where appropriate:
  - UQ-evaluation methodology and the "beat simple baselines" argument: Tran et al. 2020, *MLST*, on comparing UQ methods for materials properties. Pernot's work on calibration consistency against adaptivity (*APL Mach. Learn.* 2023), which is close to the paper's "calibrate at the pressure of use".
  - Ensemble and single-model UQ for neural-network potentials: Kahle & Zipoli 2022, *Phys. Rev. E*; Tan et al. 2023, *npj Comput. Mater.*
  - Systematic softening of universal MLIPs: Deng et al., *npj Comput. Mater.* 2025. This is essential context for the opposite stiff/soft signs in §4.1 and for why strain predicts error.
  - Extrapolation grades: Podryabinkin & Shapeev 2017, and the GRACE grade [6] already cited. These are the conceptual ancestors of the latent-distance score.
- **Fix.** Do the full-text check for Table 1, and add the works above. Discuss explicitly how the finding that "strain predicts error at fixed geometry" relates to known systematic softening and stiffening.

### Minor

1. **Abstract length.** About 310 words. Most target venues require 150–250 words. Cut the methods detail and the second-reference coverage range.
2. **Unsupported mechanism (v7 Mo7).** §4.1 says "so it is a difference in DFT settings" for ORB-v3's 0 GPa offset. That a per-element correction absorbs the offset shows it is element-additive, not that it comes from DFT settings. Say "consistent with".
3. **Tables 5 and 7 omit 25 GPa,** which is the pivotal point for E010's baseline and the dip. Table 6 omits 75 and 125 GPa. Show all seven pressures, or at least 25 GPa.
4. **Figures 2 and 6 use an older style.**
   - Panel titles use internal jargon ("E2 (all relaxed)", "E1 (topology-preserving)").
   - Labels use code names (`u_lat_max`, `v_seed`, `u_orbconf_mean`).
   - Figure 2 carries a provenance note ("MACE latent source: Kaggle GPU").
   - Redraw them in the style of Figs 3–5 with the manuscript's symbols. The file `fig3_blindness__latent_kaggle.png` should be renamed.
5. **Fig. 8.** The two pre-registered scales use identical colour and marker, and the legend says "deviation + uncertainty" where the scale is deviation + log *u* + δ. Add coverage CI bands.
6. **Fig. 4 against the text.** §4.3 says the lookup "exceeds [*u*<sub>lat</sub>] at every higher pressure". In the lanthanide panel *u*<sub>lat</sub> exceeds the lookup at 100–150 GPa. Qualify the sentence as applying to all structures.
7. **Naming of the replication.** "Protocol E007" and "registry E010" for the same study confuse readers. Use one name in the paper and give the other only in the Data and code availability section.
8. **Prose.** Nested bullet lists throughout §1–§5 make the paper read like a lab report. Convert Results and Discussion to prose paragraphs, and keep bullets for definitions.
9. **Bootstrap resamples.** "200–2,000 resamples": 200 is too few for stable 95% percentile limits. Use ≥ 1,000 everywhere, or report Monte Carlo error.
10. **Split of a quoted figure (v7 Mi4).** "Median ΔE +426 meV/atom" at 150 GPa does not name its split (Fig. 1 is calibration, Table 4 is test).
11. **Per-pressure coverage (v7 Mo2).** Say that a constant-width per-pressure interval also covers 0.89–0.92. The scores' contribution is therefore efficiency, not coverage. Report widths of score-based against constant intervals.
12. **Geometry difference between references.** WBM-MatPES structures were independently re-relaxed. Signed-error "rank agreement" between references therefore mixes energetic and geometric differences. Say so, or report it on matched geometries if available.
13. **Lanthanide definition.** Sc and Y are classed as non-lanthanide, but Y is the largest single contributor to catastrophic errors (66 of 185). Report the tail and RQ3 results with Y moved to the "rare-earth" class as a sensitivity analysis.
14. **Reference identifiers.** The arXiv identifiers of [6] (2609.40060) and [19] (2610.41801) have unusually large sequence numbers. Verify them before submission.
15. **Data availability.** The repository is not yet public. Most target journals require code and data access at submission or acceptance. Deposit on Zenodo with a DOI.
16. **Training overlap with MPtrj (v7 M6).** Still unquantified for MACE-MP-0. Alexandria and MP overlap substantially in prototypes. State it as a limitation for the latent-distance reference set.

---

## 4. Assessment of each claim against its stated evidential status

| Claim | Stated status | Assessment |
|---|---|---|
| RQ1: MACE-MP-0's *u* does not lose ranking above 25 GPa (both classes, both references) | Pre-registered gate + hypothesis-informed replication | **Supported as "no significant decline from 25 GPa"; overstated as "keeps its ability".** The non-Ln level is weak (≤ 0.30 / ≤ 0.18). The same-materials Alexandria trajectory from 25 GPa is flat to slightly declining (0.26 → 0.21), not rising. The 25 GPa anchor is the minimum (M1, C3). |
| RQ1: non-Ln step 0 → 25 GPa | Exploratory, single reference | Correctly labelled. Unreplicable with the available data; correctly said so. |
| RQ1: ORB-v3 "nothing to lose" | Gate | Supported for stand-alone ranking. Not supported as "no information" (C2). |
| RQ2: *u* ≈ composition (+ compression for Ln); tracks offsets, not residuals | Exploratory | **Largely supported, partly by construction** (M6). The residual correlation is 0.22 for non-Ln, so "little" is fairer than the abstract's implication of none. |
| RQ3: strain ranks better; *u* adds ≤ 0.05 | Exploratory, reused test split | **Supported only for DFT-volume strain at DFT geometry** (C1). The increment is at threshold, with an unresolved forking path (M5). The linear model may understate *u* (M4). |
| RQ3: distinct value in the tail (96% against 51%) | Descriptive (correctly, in STEP5) but presented as a finding | **Insufficiently tested** (M3). No CIs, no effective n, and no δ<sub>max</sub> or composition comparator. |
| RQ3: ORB-v3 head adds nothing | Exploratory | **Contradicted by the paper's own Table 8** in lanthanides (C2). |
| RQ3: detection gain from δ<sub>max</sub> | Confirmatory (v6) | Supported for MACE-MP-0. For ORB-v3, mostly pressure tracking, but the within-pressure difference is misreported (M9). |
| RQ4: non-Ln reference-robust; Ln not separable | Replication + exploratory | **Non-Ln overstated** (C3.1). **Ln "not separable" is premature** until per-element offsets and PAW choices are examined and S1 is reported (C3.2–3). |
| RQ5: calibrate per pressure; no cross-reference transfer | Secondary / exploratory | Supported. Per-pressure coverage holds by construction (correctly stated). The cross-reference under-coverage may largely reflect energy-zero offsets (C3.2), so "calibration is a property of the model–reference pair" is true but partly trivial. Say so. |
| RQ5: E004 MACE-MP-0 success | Pre-registered after exploration | Supported as a coverage result. The interpretation omits `feat`/`dev` rows and understates *u*'s role (M7). |
| Shared error R1 not supported | Confirmatory | Correctly reported, with the scale-sensitivity caveat. |
| Methodological lessons (empty permutation control; disagreement measures the judge) | Exploratory | Supported and useful. |

### Overclaiming and underclaiming

**Overclaims:**
- "needs no labels" (strain);
- "carried no energy-error information" (ORB-v3);
- "robust to the reference" (non-Ln);
- "did not lose its ability" (non-Ln);
- "distinct value … in the tail";
- title generality.

**Underclaims:**
- *u*'s role in the E004 success. Without *u*, the deviation scale covers 0.787.
- Own-uncertainty `feat` coverage (0.845) omitted.
- The S1 offset-robust replication, which strengthens RQ1 under both references, is not in the main text.

### Statistical points requested

| Point | Assessment |
|---|---|
| Multiplicity | Disclosed but unquantified. Exploratory results appear in the abstract untagged (M10). E010's Bonferroni over five primary decisions is appropriate. |
| Test-split reuse | Disclosed (§3.9). Every RQ2/RQ3 claim and the tail rest on a split used many times. The S<sub>model</sub> analysis (C1) should be pre-registered. Ideally, the RQ3 increment should be re-estimated on the E010 calibration-chemsys materials under the Alexandria labels, which have not been used for RQ3 (they were used for fitting). |
| Conditional CIs | Intervals for fitted models hold the calibration fit fixed. That is acceptable for large effects, but not for an at-threshold verdict (M4). |
| Threshold choice | Fixed before analysis (good). No practical rationale given. The 0.05 Spearman threshold also equals the paper's "small" descriptor, so "meaningful" and "small" coincide. |
| At-threshold 0.050 | Point estimate 0.0504 with interval [0.036, 0.065]: statistically indistinguishable from the threshold. The verdict also depends on the post-hoc feature-set change (M5). Report it as "at the threshold, undetermined". |
| Strain from DFT volumes | The most consequential gap (C1). |
| Catastrophic tail descriptive | It is labelled descriptive in the research notes, but the manuscript elevates it to *u*'s "distinct value" in the abstract, RQ3 answer, §5.1, §5.3 and §6. It needs the analyses in M3, or demotion to a hypothesis. |

---

## 5. Status of the v7 issues (V7_PUBLICATION_READINESS.md)

| ID | v7 issue | v8 status | Comment |
|---|---|---|---|
| C1 | `<<E005>>` placeholder; E005 described as finished | **Resolved** | No placeholders. E005 integrated (Table 6, Fig. 3, RQ5). |
| C2 | RQ1 headline depends on lanthanides | **Resolved** (superseded) | Stratified in §4.2 and tested prospectively in E010. See C3.1 and M1 for residual framing problems. |
| M1 | E004 pre-registration after E003 test results | **Resolved** | Disclosed in §3.8, Table 3 and A4. |
| M2 | Deviation reframed as reference proxy | **Resolved** | §4.7 states the identity and the overlap caveat. |
| M3 | Strain baseline missing | **Partly resolved** | Strain added and central, but computed from DFT volumes (C1). Pressure mismatch handled correctly. |
| M4 | Lookup is supervised; add offset-corrected version and label-budget curve | **Partly resolved** | Renamed "labelled" throughout. No offset-corrected lookup, no label-budget curve. |
| M5 | ORB "−0.078" is a combiner artefact | **Unresolved** | Still in §4.3 (M8). |
| M6 | Overlap claim unsupported | **Mostly resolved** | Now "at least 13.8%" and a limitation. MPtrj overlap still unquantified (Minor 16). |
| M7 | Catastrophic errors not reported | **Resolved** | Counts, median IS and exclusion sensitivity reported. Table 4 MAE still shows no medians (optional). |
| M8 | Single reference; settings not recorded | **Partly resolved** | Second reference integrated. Alexandria settings still not stated. Reference difference not decomposed (C3). |
| M9 | Target choice (absolute energy at DFT geometry; offset-insensitive label) | **Partly resolved** | Offset-corrected label used only for the ORB-v3 gate. Geometry scope disclosed but not addressed; it now matters more because of strain (C1). |
| M10 | RQ1 mislabelled confirmatory | **Resolved** | "Pre-registered gate (post-freeze amendment)". |
| M11 | Dropped pre-registered elements not reported | **Resolved** | Table 3 and Appendix A2. The "falsification rule" is not named explicitly. |
| M12 | Conformal redesign after test | **Resolved** | §3.8, A3. |
| M13 | E004 point-estimate criteria; ORB paired IS; no guarantee | **Partly resolved** | The no-guarantee statement was added. No paired intervals. ORB still "partly supported" (M7). |
| Mo1 | ORB offset-corrected blindness | **Resolved** | §4.2. |
| Mo2 | Per-pressure coverage holds by construction; constant-scale comparison | **Partly resolved** | "By construction" stated. Constant-interval comparison and the CI caveat missing (Minor 11). |
| Mo3 | Own-uncertainty `feat` scale omitted from E004 table | **Unresolved** | Only pooled iso-*u* shown. Text says "own uncertainty covered only 0.74/0.67" (M7). |
| Mo4 | Pressure-tracking share ill-defined; within-pressure difference "at chance" | **Partly resolved** | The 75% figure is gone, but "+0.0135 of +0.0180" and "at chance" remain (M9). |
| Mo5 | Paired-comparison output not saved | **Resolved** | Per the audit. |
| Mo6 | V_seed mislabelled; *u* encodes composition | **Partly resolved** | Relabelled "probe-head variance". Composition dependence by construction not acknowledged (M6). |
| Mo7 | Untested mechanism (ORB offset = DFT settings) | **Unresolved** | §4.1 wording unchanged in substance (Minor 2). |
| Mo8 | Generalisation statistics (metallicity, hull distance, symmetric forces) | **Partly resolved** | ≤ 6 atoms stated. The other statistics are absent (M11). |
| Mo9 | Exploratory numbers in abstract; resamples; one-sided tests | **Partly resolved** | Abstract still mixes statuses (M10). Resample counts still 200–2,000 (Minor 9). E010 one-sided bounds handled well. |
| Mi1 | Test replication CI | **Resolved** | [+0.065, +0.148]. |
| Mi2 | \|B\| for number of atoms | **Resolved** | ≤ 0.11 / ≤ 0.15. |
| Mi3 | 2.5–3.0× | **Resolved** | |
| Mi4 | Split of the quoted median ΔE | **Unresolved** | Minor 10. |
| Mi5 | ORB failure prevalence "rise" | **Resolved** | Now "range". |
| Mi6 | ORB ENCE | **Resolved** | Reported in §4.6. |
| Mi7 | Chemical systems against materials; S8 duplication | **Resolved in the main text** | S8 not re-checked in detail. |
| Mi8 | E1 retention split | **Resolved** | S1 table names the split. |

**Tally (32 items):** 18 resolved or mostly resolved, 10 partly resolved, 4 unresolved (M5, Mo3, Mo7, Mi4). None of the unresolved items is critical by itself. M5 and Mo3 affect stated numbers.

---

## 6. Novelty and positioning

- **Methodological novelty: none.** The paper says so (§1.6). Latent distance with conformal calibration, Mondrian/per-group conformal and disagreement ensembles are all prior work.
- **Empirical novelty: moderate and specialised.** The paper offers a pressure-resolved, within-pressure evaluation of uMLIP uncertainty on about 64k structures, with label-free and labelled baselines, a second reference and a pre-registered replication. As far as I can tell this has not been done. The claim still rests on an abstract-level literature check (M12).
- **Most transferable insights.**
  1. Under a monotone physical shift, "uncertainty keeps ranking errors" is nearly guaranteed and nearly uninformative. Evaluations must test the incremental value over a descriptor of the shift itself.
  2. A within-group permutation control is empty when groups are singletons.
  3. Disagreement with a more accurate model measures that model's accuracy.
  4. Calibration is specific to the model–reference pair.

  Insight 1 is the paper's strongest contribution. It needs C1 resolved to be convincing to a materials audience, because "strain predicts error at fixed DFT geometry" will otherwise be read as a consequence of the known systematic softening and stiffening of uMLIPs rather than as a statement about UQ.
- **Scale and scope limits.** There are two scored models (one effectively uninformative for energies), one source of materials (Alexandria-HP, ≤ 6 atoms, 55% lanthanide), energies only, single points at DFT geometries, and no new method. These limits cap the venue regardless of polish.

## 7. Clarity, structure and figures

- **Structure.** The RQ1–RQ5 organisation, explicit RQ answers and the evidential-status table work well. Appendix A is exemplary.
- **Confusing for readers:**
  - undefined "blind" rule and TP subset (M2);
  - "protocol E007 = registry E010" (Minor 7);
  - five evidence categories in Table 3 that readers will find hard to keep in mind. Consider tagging each table and figure caption with a one-word status, which is partly done already;
  - heavy bullet formatting (Minor 8);
  - many registry codes (E004, E005, E009, E010, NC1, R1, D4.1) in the main text.
- **Figures.**
  - Figs 3, 4, 5, 8 and 9 are clean and consistent.
  - Figs 2 and 6 need redrawing (Minor 4).
  - Fig. 3 should add the Alexandria calibration-split curve, the same materials as E010 (C3).
  - Fig. 5 is effective. Consider adding the AUROC increments as a second row.
  - No figure shows the tail result. A recall–flag-fraction curve (M3) would be the natural figure.
- **Tables.**
  - Table 8 is dense but correct.
  - Tables 5 and 7 should include 25 GPa (Minor 3).
  - Table 12 should include `feat`, `feat_noP` and `dev` (M7).
  - The un-numbered tail table and RQ4 agreement table should be numbered.

## 8. Title and abstract accuracy

- **Title.**
  - Over-general: "Universal Interatomic Potentials" when it is two models, and the second reference covers MACE-MP-0 only.
  - Partly inaccurate: "Under Two DFT References" when only MACE-MP-0 was evaluated against the second.
  - Stylistically awkward: the double "Under".
  - The subtitle's three nouns correspond to real findings, but "strain" is DFT-volume strain (C1).
- **Abstract.** Mostly accurate in numbers. Wording problems:
  - "needs no labels" (C1);
  - "did not lose its ability" without the non-Ln absolute level (M1);
  - "tracked per-element error offsets rather than structure-specific residuals" without the non-Ln qualifier (M6);
  - "uncertainty's distinct value lay in the tail" (M3);
  - "ORB-v3's confidence head carried no energy-error information" (C2);
  - "the two DFT references disagreed … so model and reference error could not be separated" (C3; premature before offset alignment);
  - exploratory and pre-registered numbers are not distinguished (M10);
  - length (Minor 1).
- **Significance sentence.** "benchmarked against label-free physical signals and calibrated at the pressure, and against the reference, of use" is accurate and well supported as a recommendation.

## 9. Venue tier the evidence supports

- **Current form.** Not ready for submission. A referee at any of the target journals would raise C1 and C2 at first reading.
- **After the C1–C3 and major fixes.** A solid paper for a specialised ML-for-materials venue: *Machine Learning: Science and Technology*, *Digital Discovery* or *J. Phys.: Materials*, as an evaluation or benchmark study.
- **npj Computational Materials** is plausible only if the strain-from-model-relaxation analysis (C1) shows that a deployable label-free signal beats native uncertainty, ideally with a third model with native UQ. That would turn the paper from a careful negative evaluation into a practical recommendation with a usable method.
- **Not supported.** High-impact general venues (Nature Communications, PRL, Nature Computational Science). One benchmark source with ≤ 6-atom cells, two scored models, energies only and no new method cannot carry a general claim about uMLIP uncertainty, however well the analysis is disclosed. This agrees with the v7 assessment. v8 has improved the rigour and honesty of the paper, not its scope.

## 10. Priority list for the authors

1. **C1.** Compute strain from model relaxations (pre-register first). Retitle strain as DFT-volume strain until then.
2. **C2 and M8.** Fix the ORB-v3 claims: the lanthanide conditional increment, and delete the −0.078.
3. **C3.**
   - Report the like-for-like Alexandria calibration trajectory.
   - Align per-element offsets between references and check the PAW and f-electron treatment.
   - Report S1.
   - Rewrite RQ4.
4. **M3.** Run the tail analysis with effective n, CIs, δ<sub>max</sub> and element-rarity comparators, and a recall curve, or demote the tail claim.
5. **M4–M7, M9–M12.** Then the minor items, title and abstract.
6. **Make the repository public**, and obtain a full-text literature check for Table 1.
