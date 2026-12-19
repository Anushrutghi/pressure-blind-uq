# Protocol E007 (registry ID E010): replication of the lanthanide dependence of latent-distance blindness under an independent DFT reference

**Status.** Frozen at the commit that adds this file, before any E010 prediction, label–prediction pair or outcome metric exists. The commit hash is recorded in `research/E007_RESULTS.md` and git tag `protocol-E007`.

**Alias.** The user calls this experiment "E007". The registry ID E007 is already taken by the conformal selection audit, so this experiment is **E010** in `research/EXPERIMENT_REGISTRY.csv`.

**Relation to other protocols.** This does not modify protocol v6 (tag `protocol-v6`) or the E004 protocol (tag `protocol-v7-E004`). It has no bearing on their confirmatory status.

## 1. Type of study (stated before results)

This is a **prospective, hypothesis-informed replication**. It is not an independent confirmation.

- **Where the hypothesis came from.** It arose from exploratory analyses: E005 partial and final results, then the V7 audit's post-hoc lanthanide subgroup analysis on the Alexandria test and calibration splits.
- **What is prospective.** The evaluation labels (WBM-MatPES PBE) and geometries have never been paired with MACE-MP-0 predictions for these structures.
- **What is not new.** The materials are the Alexandria-HP calibration materials, whose first-reference outcomes were seen and helped generate the hypothesis. See `research/E007_DATASET_INDEPENDENCE_AUDIT.md`.
- **What a result can show.** Whether the pattern holds under a second reference. It cannot show generalisation to new materials, cannot test the original blindness rule (no 0 GPa data), and cannot change the status of any v7 claim to "confirmatory".

## 2. Data

- **Evaluation set.** `research/e010/manifest.csv` (SHA-256 `5c8c26a30141c46cd8e99ac8e2a33659a19e8f725ece0e80cf51dbfbdd23a98d`): 19,239 WBM-MatPES structures in the v6 calibration chemical systems, at 25, 50, 75, 100, 125 and 150 GPa. Raw-file hashes are in §9.
- **Label.** e = |H_pred − H_dft| / N_atoms (eV/atom), with:
  - H_pred = E_MACE + P·V on the MatPES-relaxed structure;
  - H_dft = the WBM-MatPES entry energy (enthalpy).
  This is identical to E005.
- **Strata.** A structure is **L** (lanthanide) if its chemical system contains any element with Z = 57–71 (La–Lu), and **N** otherwise. Sc and Y count as non-lanthanide. **A** = all structures.

## 3. Model and scores (frozen; identical code path to E005)

- **Model.** MACE-MP-0 medium. Checkpoint `20231203mace128L1_epoch199model`, SHA-256 `01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845`. mace-torch 0.3.12, float64, CPU.
- **u = u_lat_max.**
  - Definition: the maximum over atoms of the mean k-NN latent distance to MPtrj reference atoms of the same element.
  - Reference: `results/latent/mace_ref.npz`, SHA-256 `9a6b0fa728c48821444ba1f4df5122e81aa1153f4f615709a338cd8f022b921a`. This is the same reference as E005; it equals the Kaggle reference to within 1e-14.
  - Missing reference: an element with fewer than K_NN reference atoms gives +∞. Such structures are retained and ranked as the most uncertain.
- **Chemistry lookup.**
  - Fit: per element and pressure, the mean |ΔE| of MACE-MP-0 against the **Alexandria-HP test split**, which is chemsys-disjoint from the evaluation set.
  - Score: the mean over the structure's unique elements; an element unseen at that pressure falls back to the pressure mean.
  - The test split is used (not calibration) so that the lookup is not fitted on the evaluation materials.
- **Other scores, secondary only:** V_seed (as in E005), and strain25 = 1 − (V/N)(P) / (V/N)(25 GPa) for the same material.

## 4. Metrics

- **B_s(P)** = Spearman rank correlation between a score and e, over the structures of stratum s at pressure P.
- **Δ_s** = B_s(150) − B_s(25) for u.
- **T_s** = Spearman correlation between the pressures (25 … 150) and the corresponding B_s(P) for u.
- **G_s** = mean over the six pressures of [B_s(lookup, P) − B_s(u, P)].

## 5. Primary hypotheses (decision family of five)

| ID | Hypothesis | Statistic | Decision |
|---|---|---|---|
| **H1-N** | In non-lanthanide structures, u's ranking does not improve, and declines, from 25 to 150 GPa (blindness rule adapted to 25 GPa as baseline) | Δ_N, T_N | "Blindness replicated" if the upper decision bound of Δ_N < 0 **and** T_N < 0. "Rise established" if the lower bound > 0 **and** T_N > 0. Otherwise inconclusive. |
| **H1-L** | Same rule in lanthanide structures | Δ_L, T_L | As H1-N |
| **H3** | The rise of u's ranking with pressure is larger with lanthanides than without | Δ_L − Δ_N | "Established" if lower bound > 0; "reversed" if upper bound < 0; otherwise inconclusive |
| **H2-N** | The chemistry lookup ranks errors better than u (non-lanthanide) | G_N | "Lookup better" if lower bound > 0; "u better" if upper bound < 0; otherwise inconclusive |
| **H2-L** | Same, lanthanide | G_L | As H2-N |

**Inference.**
- **Bootstrap.** Grouped bootstrap over chemical systems: every chemical system is resampled with replacement, with all its structures at all pressures. Strata are recomputed within each resample; a stratum is a function of chemical system.
- **Resamples and seed.** B = 2,000 resamples; seed 20261217 (numpy `default_rng`). All five statistics are computed on the same resamples.
- **Multiplicity.** Bonferroni over the five primary decisions, α = 0.05 / 5 = 0.01 one-sided per direction.
  - **Decision bounds:** the 1st and 99th percentiles of the bootstrap distribution.
  - **Reported:** 95% percentile intervals and one-sided bootstrap proportions.
- **Data sufficiency.** Each stratum × pressure cell must hold ≥ 300 structures; any cell below that is reported, and a hypothesis that uses it is declared inconclusive.

## 6. Secondary analyses (pre-specified, not in the decision family; 95% intervals, B = 2,000, seed 20261218)

- **S1 — pressure-differenced label.** d = |e_signed(P) − e_signed(25)| for the same material, P = 50 … 150. Report B(u, d) per stratum and B(150) − B(50) with an interval. This removes constant per-material offsets, including reference-settings offsets.
- **S2 — label-free strain baseline.** Report B(strain25, e) and the mean over P ≥ 50 of B(strain25) − B(u), per stratum.
- **S3 — V_seed.** B(P) per stratum (descriptive).
- **S4 — all structures.** The H1 rule on stratum A.
- **S5 — outlier sensitivity.** Exclude e > 10 eV/atom; recompute Δ, T and G for N and L (point estimates); report the number excluded.
- **S6 — agreement with the first reference for the same materials.** Signed-error Spearman between MatPES-label and Alexandria-label MACE errors, per stratum and pressure (descriptive; quantifies how far E010 can differ from the already-seen first-reference outcomes).

## 7. Exclusions and missing data

- **Failed predictions** (status ≠ ok) are excluded and counted. If more than 1% of structures fail, every result is flagged.
- **Missing u.** NaN u is excluded from metrics involving u and counted. +∞ is retained (see §3).
- **Missing 25 GPa entry.** Materials without a 25 GPa entry are excluded from S1 and S2 only; the count is reported.
- **Outliers.** No exclusions in the primary analysis; rank metrics are used.
- **No other filtering**, re-labelling or subset selection is permitted.

## 8. Prior information (disclosed before results)

Already seen; these could shape expectations.

- **Alexandria calibration, the same materials, non-lanthanide, u:** B(0 … 150) = 0.39, 0.26, 0.19, 0.16, 0.16, 0.19, 0.21. From 25 GPa: 0.26 → 0.21.
- **Alexandria test, non-lanthanide:** 0.38, 0.27, 0.24, 0.23, 0.24, 0.26, 0.30. From 25 GPa: 0.27 → 0.30.
- **Alexandria test, lanthanide only:** 0.35, 0.15, 0.32, 0.47, 0.53, 0.55, 0.56.
- **E005, MatPES labels on test chemical systems:**
  - Non-lanthanide u: B(25 … 150) = −0.08, 0.09, 0.18, 0.20, 0.23, 0.26 (a rise).
  - All structures: 0.19 → 0.55.
  - Non-lanthanide lookup (calibration-fitted): mean 0.38 vs u 0.15.
- **Code check.** The analysis code was run once on the E005 test-chemsys data, whose outcomes were already known, to check that it executes and how long it takes. Its output was written to the scratchpad and is not used as evidence.

**Expectations.**
- The priors conflict. With 25 GPa as baseline, the Alexandria non-lanthanide decline is small (calibration) or absent (test). E005's MatPES labels show a non-lanthanide rise.
- **H1-N may well come out inconclusive or as a rise.** That would mean the audit's finding C2, as stated from 0 GPa, rests on the 0 → 25 GPa step and/or the Alexandria reference.
- H1-L and H3 are expected to show a rise and a positive difference.

## 9. Execution record

- **Raw-file hashes.** WBM-MatPES files, SHA-256:
  - `matpes_P025_test_00000.json.bz2` `f1813e187e11924553d6ecd36cfcff6b166219e555da746e40cae7ab42617f1e`
  - `matpes_P050_test_00000.json.bz2` `c263412614dae76c5d62f05d1410c2b1024e40b51b60cf66b8626bc61f76737c`
  - `matpes_P075_test_00000.json.bz2` `64cc42d1b1d07e0ff277a6c49982ab77b18a869a4d32a6df53094fa2fdc74439`
  - `matpes_P100_test_00000.json.bz2` `632c565e5267b6d8886cf1362225122dd55016ebbb60940fc3d530d44bac4dc7`
  - `matpes_P125_test_00000.json.bz2` `bd1e0d45de0025d5676ad5435aed50362c7c37804413c40e234136922201c530`
  - `matpes_P150_test_00000.json.bz2` `fe060a39ca09df48dfeef0d96c1fe01eabc7a16eeb385e3782a0d3fce9547e3f`
- **Commands.**
  - Run: `PYTHONPATH=. .venv/bin/python -m pbu.e010_confirm run` (CPU; checkpointed; resumable without changing the computation).
  - Analysis: `PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python -m pbu.e010_confirm analyse`, output `research/results/E010_confirmation.json`.
- **Records.** Logs go to `research/logs/E010_run.log` and `E010_analysis.log`. Software versions are recorded in the output JSON. A registry line is written by the code.
- **No changes after outcome access.** Any deviation, including a code bug fix, is recorded in `research/E007_PROTOCOL_DEVIATIONS.md` with the original and the corrected results both reported.

## 10. Interpretation rules (fixed now)

**H1-N "blindness replicated" and H3 "established":**
- Under an independent reference, u's improvement with pressure is confined to lanthanide compounds.
- Audit finding C2 is supported as **reference-robust** (on already-seen materials, 25–150 GPa).
- The v7 RQ1 headline must be restricted accordingly.

**H1-N "rise established":**
- Outside lanthanides, u's ranking *does* improve from 25 to 150 GPa under the second reference.
- C2 is **weakened**: the non-lanthanide decline seen on Alexandria is specific to the 0 → 25 GPa step and/or to the Alexandria reference.
- The RQ1 "not blind" verdict is then not shown to be lanthanide-driven above 25 GPa.

**H1-N inconclusive:**
- C2 remains **unresolved** under the second reference.
- It must not be reported as supported or rejected.

**H3 "established"** with H1-N not "blindness replicated":
- Lanthanide compounds amplify u's apparent improvement, but are not its sole source.

**H2:**
- "Lookup better" in a stratum replicates the RQ2 ordering there, with a lookup fitted on different materials.
- "u better" contradicts it.
- "Inconclusive" means unresolved.

**Applies to every outcome.**
- No outcome makes RQ1 or any v7 result confirmatory.
- No outcome establishes generalisation to materials outside Alexandria-HP.
- Every primary and secondary outcome is reported, including inconclusive and contrary ones.
