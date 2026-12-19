# Protocol E014: external validation on OpenCSP

Status: **pre-registered confirmatory for MACE-MP-0 medium** on a population no model in this project has been run on. Committed and tagged `protocol-E014-E018` before any model output on OpenCSP exists.

**Seen so far:** geometry, DFT energies, forces and pressures of OpenCSP (needed for sampling), the published paper, and all Alexandria results. **Not seen:** any prediction, error or uncertainty on OpenCSP.

## Data
- OpenCSP (arXiv:2509.10293; AIS Square dataset 369; CC BY 4.0). `opencsp.tar` 1,161,994,240 bytes, SHA256 in `data/raw/opencsp/SHA256SUMS`. The archive holds 1,195,867 structures; the paper states 1,522,206. The difference is unexplained and is reported.
- DFT: ABACUS, PBE, norm-conserving pseudopotentials, 1360 eV cutoff, **no spin polarisation, no Hubbard U**. MACE-MP-0 was trained on spin-polarised VASP PAW data, with U for some oxides and fluorides. Energy errors therefore include a reference difference; force and pressure errors include a smaller one.
- Structures are snapshots of random-search relaxations: not DFT-relaxed, mostly non-zero forces, 8–32 atoms. This is a shift in structure type as well as pressure.

## Population
CALYPSO-derived entries only (paths containing mptrj, pay or single are excluded). Excluded: every chemical system present in Alexandria-HP or anywhere in MPtrj. One structure per chemical system. Seed 20261233.
- **Offset set:** 2,500 structures with |P| ≤ 10 GPa; used only to fit reference offsets.
- **Development:** 2,000; **Test:** 5,000. Both stratified equally over five DFT-pressure bins (0–20, …, 80–100 GPa) and over N / L. "All" is therefore a design-weighted average, not the natural mix.
- The three sets share no chemical system.

## Quantities (MACE-MP-0 medium, float32)
- **u:** frozen latent distance (same reference as v9).
- **S_iso:** 1 − V/V0_iso, where V0_iso is the volume at which the model's own pressure is zero under isotropic scaling (`research/ext/iso.py`). Label-free. On 600 Alexandria calibration structures it correlates 0.89–0.90 with DFT strain. It is used because OpenCSP has no 0 GPa partner structures.
- **Energy error (primary label):** |(E_DFT − E_MACE)/n − Σ_z x_z c_z|, with per-element offsets c_z from **Huber regression on the offset set** (low pressure only, so compression errors are not absorbed). Sensitivity: least squares, least absolute deviation, and Huber fitted on the development set at all pressures. Huber is named primary here, before any result.
- Elements with fewer than 5 offset structures: structures containing them are dropped from energy analyses and counted.
- **Force error:** RMSE over atoms. **Pressure error:** |P_model − P_DFT|. Neither needs alignment.
- B: mean over bins of the within-bin Spearman correlation. Increments: linear rank models fitted on development, evaluated on test.

## Primary decisions (7; family-wise 5%, intervals at 1 − 0.05/7)
| ID | Statement tested | Supported if |
|---|---|---|
| V1 | u ranks energy errors weakly in N | upper bound of B(u) < 0.30 |
| V2 | strain beats u for energy in N | lower bound of B(S_iso) − B(u) > 0 |
| V3 | u beats strain for energy in L | upper bound of B(S_iso) − B(u) < 0 |
| V4 | u adds meaningfully beyond strain (energy, all) | lower bound > 0 and estimate ≥ 0.05 |
| V5 | strain beats u for force errors (all) | lower bound of the difference > 0 |
| V6 | u's top decile holds more of the worst 1% of energy errors than strain's (all) | lower bound > 0 |
| V7 | ensemble standard deviation ranks energy errors better than u (all; errors of the medium model) | lower bound > 0 |

A bound on the opposite side of the threshold is reported as **contradicted**; otherwise **inconclusive**. 4,000 bootstrap resamples over chemical systems, seed 20261234.

## Secondary
Budget curves and precision–recall (errors > 0.1, > 1 eV/atom, worst 5%); results by cell size; pressure errors; CHGNet latent distance; Alexandria-calibrated 90% intervals evaluated here; estimator sensitivity; per-bin values.

---

# Protocol E018: lanthanide test with collapse-free model strain

Status: **pre-registered, hypothesis-informed**, on the reused Alexandria test split. No S_iso value exists on the test split.

- **Why:** E011 found u better than model strain for lanthanides, but the result was inconclusive without collapsed or non-converged relaxations (120 materials). S_iso needs no relaxation.
- **Sample:** every test-split material, one per chemical system (first in a seeded shuffle, 20261235), at 50, 100 and 150 GPa: up to 3,193 materials, against 240 in E011.
- **Primary (2; each at 1 − 0.05/2):** G_s = mean_P [B(S_iso) − B(u)] in N and in L; "strain better", "u better" or "inconclusive" by the sign of the interval. 4,000 resamples, seed 20261236.
- **Secondary:** the same for S_DFT; agreement of S_iso with S_DFT; errors after removing per-element offsets fitted on calibration; leave-one-element-out G_L (does one element drive it?); error growth e(P) − e(0) as target; MPtrj frame count of the rarest element as a covariate.
- **Rule:** if L is "inconclusive" or "strain better", the v9 statement that uncertainty is the better lanthanide warning is withdrawn.
