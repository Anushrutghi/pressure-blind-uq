# Dataset independence audit for the proposed confirmation experiment

**Naming.** The user calls this experiment "E007". In the experiment registry, **E007 is already assigned** to the conformal selection audit (`research/results/E007_selection_audit.json`). To avoid a collision, this experiment is registered as **E010**. Its files carry the user's requested names (`E007_*.md`, `research/protocols/protocol-E007.md`), and every file states the alias.

**Date.** 2026-12-17. The audit was carried out before any E010 model prediction or outcome metric existed.

**Purpose.** To establish what the candidate evaluation set (the WBM-MatPES structures in the v6 *calibration* chemical systems) has and has not been exposed to, and therefore what kind of evidence an evaluation on it can provide.

## 1. Candidate set

Built by `research/e010/build_manifest.py`, which reads identifiers and composition only and never reads or stores DFT energies.
- Manifest: `research/e010/manifest.csv`, SHA-256 `5c8c26a30141c46cd8e99ac8e2a33659a19e8f725ece0e80cf51dbfbdd23a98d`.
- Statistics: `research/e010/manifest_stats.json`.

| Quantity | Value |
|---|---|
| WBM-MatPES entries (all) | 47,792 (calibration 19,239 / test 18,980 / validation 9,573 chemsys) |
| Selected (calibration chemsys) | **19,239 structures, 3,436 materials, 3,040 chemical systems** |
| Per pressure (25 / 50 / 75 / 100 / 125 / 150 GPa) | 3,294 / 3,182 / 3,202 / 3,282 / 3,286 / 2,993 |
| Containing a lanthanide (La–Lu) | 9,986 (51.9%) |
| Duplicate keys | 0 |
| 0 GPa structures | **none** (WBM-MatPES covers 25–150 GPa only) |

## 2. Exposure checks

| Check | Method | Result |
|---|---|---|
| Exact structure identifiers (mat_id@P) shared with E005 | set intersection with `wbm_test_mace.parquet` | **0** |
| Material identifiers shared with E005 | set intersection | **0** |
| Chemical systems shared with E005 | set intersection | **0** (splits are chemsys-disjoint by construction) |
| MACE predictions or errors ever computed on these WBM structures | search of `research/results/`, `results/`, registry and the full session transcript (all executed commands) | **None.** E005's runner scored only `split == "test"`; its only output from other splits is the count line in `research/logs/E005_wbm.log` |
| WBM-MatPES reference labels inspected | transcript + `audit/scripts/inspect_pressure_data.py` | On 2026-12-16 the raw files were parsed for a data audit. Energies were loaded only to count polymorph pairs and compute per-pressure file statistics (counts, cell sizes, volumes, forces); see `audit/results/data_audit.json`. **No label was compared with any model prediction, and no energy statistic was reported.** Labels were read; outcomes were never computed. |
| Derived metrics previously generated on this set | search of result files | None |
| **Same materials in Alexandria-HP** | manifest vs `alex_pressure_records.pkl` | **19,239 / 19,239 structures are materials of the Alexandria-HP *calibration* split** (0 in other splits) |
| Uses of those Alexandria calibration materials | project history | Their Alexandria labels and MACE predictions were used to: (i) run the stage-1 blindness gate; (ii) fit the frozen detector C; (iii) fit the isotonic conformal scales; (iv) fit the chemistry lookup used in E001/E005; (v) **form the hypothesis under test.** The audit's post-hoc lanthanide check computed the non-lanthanide B(P) on these very materials (calibration: B150 − B0 = −0.178 [−0.247, −0.104]; B(25) = 0.26 → B(150) = 0.21). |
| Correlation between the two references' errors | E005 (test chemsys) | Signed-error Spearman 0.66 → 0.97 (non-lanthanide) and 0.26 → 0.86 (all), 25 → 150 GPa. So MatPES-label outcomes on these materials are partly predictable from their already-seen Alexandria outcomes, strongly so for non-lanthanide structures at high pressure. |
| Hypothesis-generating subgroup | audit addendum, 2026-12-17 | The lanthanide stratum was defined after E005 partial results and after the Alexandria test and calibration subgroup analyses had been seen. |
| Training data of the scored model | provenance | MACE-MP-0 is trained on MPtrj (Materials Project relaxations). WBM-MatPES structures are not in MPtrj. Chemically similar MP structures may exist (not quantified). |

## 3. What is new, and what is not

**New (never observed):**
- MatPES-PBE reference labels paired with MACE predictions for these materials;
- the MatPES-relaxed geometries' MACE predictions, uncertainty scores and errors.

**Not new:**
- the materials themselves;
- their Alexandria-reference MACE errors and uncertainty scores at the Alexandria geometries;
- the lanthanide/non-lanthanide composition of the set;
- the hypothesis, which was generated partly from these same materials.

## 4. Verdict

The set is **not untouched confirmation data** and must not be described as such. It is **suitable for one stated purpose only**: a *prospective, hypothesis-informed replication under an independent DFT reference*. The question it can answer is: does the lanthanide-dependence of MACE-MP-0's latent-distance ranking under compression hold when errors are measured against a second, independently computed reference and geometry, for materials whose first-reference behaviour is already known?

Specifically, it **cannot**:
1. provide independent-materials confirmation of RQ1 or of the audit's finding C2;
2. upgrade any v7 result to confirmatory status;
3. test the original blindness rule, which needs B(0), because there is no 0 GPa data;
4. separate "reference robustness" from "same-material repetition".

A positive replication would show the pattern is not an artefact of the Alexandria reference. It would not show that it generalises to new materials.

**A truly independent test would need** materials outside Alexandria-HP with high-pressure DFT labels; none are available on disk. That remains future work (V7_PUBLICATION_READINESS §4).

**Decision.** Proceed, with the purpose, labels and limitations above written into the frozen protocol.
