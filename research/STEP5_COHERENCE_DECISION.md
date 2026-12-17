# Step 5: is the original research question still coherent?

**Rule.** Fixed before any step-4 result, in `research/protocols/plan-step4-information-content.md` (commit f7619c2):
- An increment is **meaningful** if ΔAUROC ≥ 0.02 or ΔSpearman ≥ 0.05, with the 95% interval excluding 0.
- **Coherent as posed** if the value of u beyond label-free physics is meaningful for MACE-MP-0 in **both** strata.
- **Reframe** if it is meaningful in neither.
- **Mixed** if meaningful in one stratum only.

## The value of MACE-MP-0's latent distance u beyond label-free physics (Alexandria test split, 25–150 GPa)

**(a) The plan's pre-specified feature set: strain + model pressure mismatch** (`research/results/STEP4_information_content.json`)

| Stratum | ΔSpearman [95% CI] | ΔAUROC (F-abs) [95% CI] | Meaningful? |
|---|---|---|---|
| All | +0.007 [+0.004, +0.010] | +0.003 [+0.001, +0.005] | no |
| Non-lanthanide | +0.024 [+0.016, +0.030] | +0.009 [+0.004, +0.014] | no |
| Lanthanide | +0.002 [−0.000, +0.004] | +0.002 [−0.000, +0.005] | no |

→ Rule outcome: **Reframe.**

**(b) The corrected, practically label-free set: strain only** (deviation D4.1, `research/results/STEP4_f1only.json`)

The plan wrongly classified the pressure mismatch as label-free. At the DFT geometry it is essentially the model's stress error against DFT, and it is zero after a model relaxation.

| Stratum | ΔSpearman [95% CI] | ΔAUROC (F-abs) [95% CI] | Meaningful? |
|---|---|---|---|
| All | +0.046 [+0.036, +0.055] | +0.013 [+0.007, +0.018] | no (just below) |
| Non-lanthanide | **+0.0504 [+0.0355, +0.0646]** | +0.019 [+0.009, +0.028] | **yes, by 0.0004; the interval includes values below the threshold** |
| Lanthanide | +0.024 [+0.014, +0.034] | +0.006 [−0.002, +0.014] | no |

→ Rule outcome: **Mixed** (non-lanthanide only, at the threshold).

**For comparison, the reverse direction is large in every stratum.**

| What is added | Stratum | ΔSpearman [95% CI] |
|---|---|---|
| Strain beyond u | All | +0.146 [+0.129, +0.165] |
| Strain beyond u | Non-lanthanide | +0.273 [+0.236, +0.311] |
| Strain beyond u | Lanthanide | +0.074 [+0.058, +0.091] |
| Labels (lookup) beyond strain + u | All | +0.048 [+0.040, +0.057] |

## Decision

1. **Under the plan's own feature set, the pre-specified outcome is "Reframe".** Under the corrected, practically label-free set it is "Mixed", carried by a non-lanthanide increment that sits exactly at the threshold. Both outcomes are reported. **Neither supports keeping the original question as posed.**
2. **The original question ("does uncertainty go blind under compression?") is no longer coherent as the central question.**
   - It has a well-supported answer: no, not above 25 GPa, in either chemistry class or under either reference.
   - But that answer is largely uninformative, because compression itself ranks the errors. A score that tracks compression and composition cannot go blind when errors grow with compression and composition.
3. **Reframed central question for v8:** *What information do the uncertainty estimates of universal interatomic potentials carry under compression, and what do they add to physical and chemical signals that are already available?*
   - The blindness test is kept as one sub-question (RQ1).
4. **Restriction (from the Mixed outcome).**
   - Any statement that MACE-MP-0's uncertainty adds value beyond compression is limited to non-lanthanide compounds, is described as small and at the threshold, and is not presented as established.
   - For lanthanide compounds, u adds little beyond strain (+0.024), and its relation to error is reference-dependent (E010).
5. **What uncertainty does add.** It flags catastrophic failures.
   - Within each pressure (25–150 GPa, pooled over pressures), the top 10% of structures by u contain 96% of MACE-MP-0 errors above 10 eV/atom (185 events, all strata); strain catches 51%.
   - This is a descriptive tail result, reported as such (step-4 part C).
   - **Check:** none of the 185 catastrophic structures has u = +∞. The 306 structures with u = +∞, mostly Pa-containing, contain no catastrophic errors. The recall therefore comes from large finite latent distances.
   - **Caveat:** the catastrophic errors concentrate in Y- and lanthanide-containing compounds (Y 66, Pr 53, Nd 52, Sm 47, La 43 of 185). These are labels for which the two DFT references disagree most, so this strength is subject to the same reference caveat (E010).

## ORB-v3 (for completeness; the rule was stated for MACE-MP-0)

| Stratum | u beyond strain: ΔSpearman [95% CI] | ΔAUROC [95% CI] | Meaningful? |
|---|---|---|---|
| Non-lanthanide | +0.007 [+0.001, +0.012] | +0.003 [−0.002, +0.007] | no |
| Lanthanide | **+0.071 [+0.055, +0.089]** | +0.049 [+0.032, +0.066] | yes |

- **Context.** ORB-v3's head alone ranks energy errors at chance (mean B 0.03–0.08). Its value appears only *conditional on strain*, in lanthanide compounds: a suppressor-type effect.
- **Status.** Exploratory and unexplained. It is reported, and not interpreted as evidence that the head is an energy-uncertainty estimate.
- **Labels.** For ORB-v3, labels (the lookup) add +0.23 to +0.31 beyond strain + head, reflecting its element-dependent offsets.

## Addendum (2026-12-17, after the v8 review): nonlinear sensitivity
Post-hoc check: the same strain-only test with gradient-boosted trees in place of linear and logistic models (`pbu/step4_nonlinear.py`, committed before running; output `research/results/STEP4_nonlinear.json`).

| Stratum | u beyond strain, linear | u beyond strain, boosted | strain beyond u, boosted |
|---|---|---|---|
| All | +0.046 [0.036, 0.055] | **+0.069 [0.058, 0.079]** | +0.170 [0.154, 0.188] |
| Non-lanthanide | +0.050 [0.036, 0.065] | +0.045 [0.028, 0.060] | +0.300 [0.266, 0.332] |
| Lanthanide | +0.024 [0.014, 0.034] | **+0.056 [0.043, 0.071]** | +0.102 [0.083, 0.121] |

**The classification depends on model form.**
- Linear models meet the threshold for non-lanthanides only.
- Boosted models meet it for all structures and for lanthanides.

**Revised wording.** The pre-set rule's verdict is therefore unstable. v9 describes the value of u beyond strain as **small to modest (+0.02 to +0.07 Spearman), near the pre-set threshold, and smaller than the value of strain beyond u (+0.07 to +0.30)**, not as "little" or "absent".

**What stands.** The decision to retire the blindness question as the central question stands: it rested on the ranking being largely explained by compression and composition, which these numbers confirm.
