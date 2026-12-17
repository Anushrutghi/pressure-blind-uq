# E007 (registry E010) claim assessment

**Basis:**
- `research/E007_RESULTS.md`; frozen protocol `research/protocols/protocol-E007.md` (commit 525f661).
- Interpretation rules from protocol §10, applied verbatim.
- E010 is a hypothesis-informed replication on already-seen materials. **No claim below is confirmatory, and none is established for materials outside Alexandria-HP.**

**Conflict of interest (restated).** The main hypothesis under test, audit finding C2, was proposed by the same analyst. The outcome goes against it, and is reported with the prominence committed to beforehand.

## 1. All five primary decisions (fixed order)

| ID | Verdict | Effect size [95% CI] | Rule applied (§10) |
|---|---|---|---|
| H1-N | Rise established (blindness **not** replicated) | Δ_N = +0.25 [+0.18, +0.33] | "Outside lanthanides, u's ranking *does* improve from 25 to 150 GPa under the second reference. C2 is **weakened**: the non-lanthanide decline seen on Alexandria is specific to the 0 → 25 GPa step and/or to the Alexandria reference." |
| H1-L | Rise established | Δ_L = +0.31 [+0.26, +0.36] | (descriptive of the L stratum) |
| H3 | Inconclusive | +0.06 [−0.03, +0.15] | "H3 inconclusive: lanthanide amplification of the rise is **unresolved**." |
| H2-N | Lookup better | G_N = +0.27 [+0.22, +0.32] | "Replicates the RQ2 ordering there, with a lookup fitted on different materials." |
| H2-L | u better | G_L = −0.17 [−0.21, −0.13] | "Contradicts it." Reference-confounded, so it cannot be attributed to model uncertainty (see §3). |

## 2. Claim-by-claim status

| # | Claim | Source | Status after E010 | Reasoning |
|---|---|---|---|---|
| 1 | **Audit finding C2:** "The RQ1 headline holds only because of lanthanide compounds; outside them, MACE-MP-0's latent distance meets the blindness rule" | V7 audit addendum (post-hoc, Alexandria, from 0 GPa) | **Weakened. Its strong form is rejected for 25–150 GPa under the MatPES reference.** | Under the second reference, the non-lanthanide ranking rises from 25 to 150 GPa (H1-N). On Alexandria, the same materials show 0.26 → 0.21 from 25 GPa, small and not tested for significance. The Alexandria non-lanthanide decline from 0 GPa is mostly the 0 → 25 GPa step (0.39 → 0.26). That step **cannot be tested** here (no 0 GPa data) and remains a post-hoc Alexandria-only observation. **What survives of C2:** on Alexandria, non-lanthanide u-ranking drops between 0 and 25 GPa and does not recover by 150 GPa. **What does not survive:** the claim that u goes blind across 25–150 GPa outside lanthanides. |
| 2 | **v7 RQ1:** "Uncertainty did not go blind: MACE-MP-0's latent distance ranked energy errors better at 150 than at 0 GPa" | Pre-registered gate, post-freeze amendment (Alexandria) | **Supported as a direction above 25 GPa in both strata under the second reference; weakened as a statement of usefulness** | The rise replicates in both strata (H1-N, H1-L; S4: +0.30 for all structures) and under the pressure-differenced label (S1). But non-lanthanide u-ranking is weak in absolute terms: B ≤ 0.18 (MatPES) and ≤ 0.30 (Alexandria). "Not blind" must not be read as "informative" for those structures. The 0 GPa comparison point is untested here. RQ1 is still not confirmatory (V7 audit M10). |
| 3 | **v7 RQ2:** "The chemistry lookup ranks MACE-MP-0 errors better than uncertainty; most of u's ranking is available from composition and pressure" | E001 (exploratory) | **Split by stratum.** Non-lanthanide: **supported** (replicated, large effect, lookup fitted on different materials). Lanthanide: **contradicted, but reference-confounded → unresolved** | H2-N +0.27; H2-L −0.17. The lookup encodes Alexandria-specific per-element error levels, and the two references disagree strongly for lanthanides (S6: 0.15–0.80). So H2-L partly measures reference disagreement. The v7 wording "most of u's ranking is available from composition and pressure" holds for non-lanthanide structures only. |
| 4 | **Audit observation M3:** "A label-free compression strain ranks MACE errors better than u" | V7 audit (Alexandria, point estimates) | **Supported for non-lanthanide structures; reversed for lanthanide structures; small overall** | S2: +0.36 [+0.31, +0.41] (N), −0.13 [−0.17, −0.10] (L), +0.05 [+0.02, +0.08] (A), under the second reference. The audit's general statement must be narrowed by stratum. |
| 5 | "u is informative for lanthanide compounds" | E010 H1-L, S1-L, S3-L | **Unresolved** | u ranks MatPES-label errors well (B 0.31 → 0.63). But the references disagree for lanthanides, and errors against MatPES are about 7× those against Alexandria. Model error and reference artefact cannot be separated with these data (class c). |
| 6 | "The rise of u's ranking with pressure is lanthanide-driven" (H3) | E010 | **Unresolved** | Inconclusive. The point estimate is small (+0.06); the interval width is 0.18. |
| 7 | Any claim of independent confirmation or generalisation to new materials | — | **Not supported (not testable)** | Same materials; see the independence audit. |
| 8 | Reference robustness of the non-lanthanide pattern | E005 + E010 | **Supported** (on Alexandria materials) | E005 (test chemsys) and E010 (calibration chemsys) both show a non-lanthanide u-rise under MatPES. Non-lanthanide references agree at ≥ 0.91 from 75 GPa. |

## 3. Separating model behaviour from reference disagreement

- **Model-uncertainty behaviour (class a).** Outside lanthanides, the two references agree closely at ≥ 75 GPa. There:
  - u's ranking rises with pressure but stays weak;
  - a lookup fitted on other materials ranks errors much better;
  - compression strain ranks them better still.
  
  These are statements about MACE-MP-0's uncertainty.
- **Reference disagreement (class b/c).** For lanthanide compounds, the references disagree by up to several eV/atom, so u's apparent skill, the lookup's failure and the size of the rise cannot be attributed to the model. The v7 result that depends most on lanthanides (RQ1 on Alexandria) therefore rests on the compounds whose labels are least reliable. E010 does not change that.
- **Mixed (class c).** At 25 GPa the non-lanthanide references agree only at 0.69, and u's B(25) differs between references for the same materials (−0.07 vs +0.26). Part of the non-lanthanide rise is a reference-dependent starting point.

## 4. Overall verdict for the user's question

**"Which claims are supported, weakened, rejected or unresolved":**

| Status | Claims |
|---|---|
| **Supported** | RQ1 direction above 25 GPa, in both strata, under a second reference (#2, direction only). Lookup > u for non-lanthanide structures (#3-N). Strain > u for non-lanthanide structures (#4-N). Non-lanthanide pattern is reference-robust (#8). |
| **Weakened** | Audit finding C2 (#1). RQ1 as a statement of usefulness (#2). RQ2 as a general claim (#3). M3 as a general claim (#4). |
| **Rejected** | C2's strong form (u blind across 25–150 GPa outside lanthanides) under the MatPES reference (#1). Any claim of independent confirmation (#7). |
| **Unresolved** | u's informativeness for lanthanides (#5). Lanthanide-driven rise (#6). Lookup vs u for lanthanides (#3-L). The Alexandria 0 → 25 GPa non-lanthanide drop (part of #1). Generalisation to new materials. |

**Consequence for the research programme (step 3, to be completed in the reassessment).**
- The audit's headline caveat, "RQ1 depends on lanthanides", must be withdrawn in its strong form.
- It is replaced by a more useful and better-supported statement. Above 25 GPa, MACE-MP-0's uncertainty does not go blind in either chemistry class. But for non-lanthanide compounds its ranking is weak, and cheap information (a lookup from other materials; compression strain) ranks the same errors much better. For lanthanide compounds, uncertainty and reference error cannot yet be told apart.
- This directly motivates the step-4 analysis of what u captures beyond label-free physics.
