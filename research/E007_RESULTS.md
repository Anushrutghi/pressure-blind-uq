# E007 (registry E010) results: replication under the WBM-MatPES reference

**Study type:** prospective, hypothesis-informed replication. It is **not** an independent confirmation and **not** confirmatory: the materials are Alexandria calibration materials that were already seen (`research/E007_DATASET_INDEPENDENCE_AUDIT.md`).

## Execution record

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

## Sample sizes and precision by stratum

| Stratum | Structures | Materials | Chemical systems | Per-pressure cells (25 … 150 GPa) | u = +∞ |
|---|---|---|---|---|---|
| N (no lanthanide) | 9,253 | 1,578 | 1,354 | 1,574 / 1,549 / 1,564 / 1,567 / 1,567 / 1,432 | 304 |
| L (lanthanide) | 9,986 | 1,858 | 1,686 | 1,720 / 1,633 / 1,638 / 1,715 / 1,719 / 1,561 | 37 |
| A (all) | 19,239 | 3,436 | 3,040 | — | 341 |

- **Cell minimum.** No cell is below the 300-structure minimum.
- **Precision of the strata.** The two strata are similar in size. Their intervals differ in width: H1-N 0.15 vs H1-L 0.10 (95% width). Some of this comes from the N stratum's lower and noisier correlations.

## The five primary decisions (fixed order)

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

## Secondary analyses (pre-specified; 95% intervals; not decisions)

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

## Reference-specific classification (commitment 13)

| Finding | Class | Reason |
|---|---|---|
| H1-N (non-lanthanide rise) | **(a), with a caveat at low pressure** | The references agree well for non-lanthanide structures from 75 GPa up (S6 ≥ 0.91), so the rise mainly reflects model-uncertainty behaviour. At 25 GPa agreement is 0.69, and B(25) = −0.07 differs from Alexandria's +0.26 for the *same materials*. Part of Δ_N comes from a reference-dependent starting point. |
| H1-L (lanthanide rise) | **(c) not separable** | Inter-reference agreement for lanthanides is 0.15–0.80, and MatPES-label errors are about 7× the Alexandria ones. u could be ranking model error, reference offsets that correlate with element identity, or both. |
| H3 | (c) | It is built on H1-L. |
| H2-N (lookup > u) | **(a)** | The lookup was fitted on the Alexandria test split, different materials. The references agree for non-lanthanide structures. |
| H2-L (u > lookup) | **(b)/(c)** | The lookup carries *Alexandria-specific* per-element error levels. For lanthanides those differ strongly from MatPES (S6), so the lookup is transferred across references where the references disagree. This is evidence of reference disagreement as much as of u's skill. |
| S2-N (strain ≫ u) | (a) | As for H2-N. |

## Summary

**All five primary decisions:**

| ID | Hypothesis | Verdict | Effect size [95% CI] |
|---|---|---|---|
| H1-N | Non-lanthanide blindness | **Not replicated**; rise established | +0.25 [+0.18, +0.33] |
| H1-L | Lanthanide blindness | Rise established | +0.31 [+0.26, +0.36] |
| H3 | Larger rise with lanthanides | Inconclusive | +0.06 [−0.03, +0.15] |
| H2-N | Lookup better than u (non-lanthanide) | Lookup better | +0.27 [+0.22, +0.32] |
| H2-L | Lookup better than u (lanthanide) | u better | −0.17 [−0.21, −0.13] |

Interpretation follows the frozen rules (protocol §10) in `research/E007_CLAIM_ASSESSMENT.md`.

## Erratum (2026-12-17, after the v8 numerical audit)
The statement that lanthanide MatPES-label errors are "about 7× the Alexandria ones" is wrong.
- **7× is not a reference comparison.** It is the ratio of lanthanide to non-lanthanide MAE, both against MatPES (7,131 / 1,010 meV/atom at 150 GPa).
- **The correct comparison** uses the same lanthanide structures. Their MatPES/Alexandria MAE ratio is 17.5 at 25 GPa and 2.5 at 150 GPa. For non-lanthanide structures it is 2.1 and 1.1.
- **No primary decision is affected.**
