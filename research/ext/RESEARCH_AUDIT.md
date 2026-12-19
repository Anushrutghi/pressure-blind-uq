# Research audit (start of the extension programme, 2026-12-18)

Object audited: `paper/manuscript_v9.md` at commit 64adccc, its supplement, protocols, registry and stored raw outputs.
Performed by an AI assistant (Claude). It is **not** independent human peer review.

## 0. Method

- Read the manuscript, protocols, registry, status notes and the v9 re-audit; listed the git history and tags.
- Re-computed the headline numbers from stored raw outputs with a new script that imports no project code:
  `research/ext/audit/independent_recompute.py` → `independent_recompute.json`.
- Ran the existing test suite: 23 passed.
- Not re-run: the original GPU inference (Kaggle), DFT, and the bootstrap intervals of v9.

| Check | v9 | Re-computed |
|---|---|---|
| MACE / ORB / MatterSim MAE at 150 GPa (meV/atom) | 2,018 / 182 / 75 | 2,018.0 / 181.9 / 74.9 |
| u_lat ranking, all, 0 → 150 GPa | 0.38 → 0.49 | 0.380 → 0.487 |
| u_lat ranking, non-lanthanide, 25 / 150 GPa | 0.27 / 0.30 | 0.272 / 0.297 |
| u_lat ranking, lanthanide, 25 / 150 GPa | 0.15 / 0.56 | 0.151 / 0.557 |
| Recall of errors > 10 eV/atom, u / strain (top decile) | 96% / 51% | 96.2% / 51.4% |
| E010 u_lat ranking at 150 GPa, N / L | 0.18 / 0.62 | 0.182 / 0.625 (per atom) |
| E011 G, N / L | +0.23 / −0.17 | +0.230 / −0.173 |
| Chemical systems shared between splits | 0 | 0 / 0 / 0 |

## A. Demonstrated (within the stated scope)

1. MACE-MP-0, ORB-v3 and MatterSim energy errors at DFT geometries grow with pressure on Alexandria-HP.
2. MACE-MP-0's latent distance ranks energy errors weakly for non-lanthanide compounds at every compressed pressure (ρ ≤ 0.30).
3. Compression strain from DFT volumes ranks MACE-MP-0 errors better than its latent distance from 50 GPa up, in both classes.
4. ORB-v3's confidence head ranks force errors (ρ ≈ 0.6) but not energy errors.
5. Intervals calibrated on one DFT reference under-cover on the other.

## B. Suggested only

1. That the findings describe "uMLIP uncertainty". They describe two models, with different uncertainty types.
2. That uncertainty is the better warning for lanthanides when strain comes from the model (inconclusive once collapsed or non-converged relaxations are excluded).
3. That the latent distance is a practically useful catastrophic-failure screen (one model, one dataset, post hoc, 85 chemical systems).
4. That the two references differ "mainly by per-element offsets" (true of the typical structure, not of the tail).

## C. Unverified

1. Any claim on structures that do not come from Alexandria. E005 and E010 reuse Alexandria materials.
2. Any claim on cells with more than 6 atoms or away from DFT-relaxed geometries.
3. Whether true ensemble variance behaves like the latent distance. V_seed is a set of probe heads on one frozen backbone, not an ensemble.
4. Whether uncertainty saves DFT calculations at a fixed budget against strain or composition baselines.
5. Overlap of MPtrj with Alexandria-HP materials.

## D. Exploratory

Chemistry lookup, incremental value, composition R², catastrophic recall, E005, cross-model deviation, error decomposition, nonlinear sensitivity, tail robustness, offset alignment, DFT selection, force/stress checks. E011 was pre-registered, but as an exploratory test on a reused split.

## E. Confirmatory or pre-registered

- Protocol v6: detection gain of C (met, but small); shared error R1 (not supported).
- RQ1 gate: criterion committed after the v6 tag. Prospective for MACE; unclear for ORB (predictions existed six minutes earlier).
- E004: committed before its single evaluation, after related test results existed.
- E010: a **hypothesis-informed** replication with new labels on previously seen materials. Not an independent confirmation.

## F. Reference-dependent

- The lanthanide results (raw rank agreement between references 0.15 at 25 GPa).
- The non-lanthanide rise in E010 (+0.25), which disappears after alignment.
- Lookup versus uncertainty for lanthanides.
- Interval coverage.

## G. Dependent on post-hoc decisions

1. Huber rather than least-squares alignment. Both were specified, neither was named primary, and the choice followed the results. The lanthanide rise holds under outlier-resistant fits and not under least squares.
2. The lanthanide / non-lanthanide split itself.
3. The 10 eV/atom catastrophic threshold.
4. Strain-only feature set (F1), adopted after the first step-4 output.

## H. Reproducible from existing data

All ranking, incremental-value, selection, force/stress, calibration and alignment analyses. **Gap:** `results/singlepoints/*.parquet` (per-structure predictions behind Tables 4–9) are git-ignored. They are not in the public repository, and the history bundle holds only committed files, so they are not in it either. They need to be deposited (Zenodo).

## I. Needs new resources

| Need | Status |
|---|---|
| Further model checkpoints | MACE-MP-0 small and large, CHGNet 0.3.0: public, run on this CPU |
| Independent compressed structures with energies and forces | OpenCSP (arXiv:2509.10293; CC BY 4.0; 1.16 GB): found, being downloaded |
| Larger model relaxation sample | CPU hours only |
| ORB-v3 or MatterSim on new structures | GPU / Kaggle session run by the author; not scriptable from here |
| New DFT on lanthanides (DFT+U, hybrid, all-electron) | HPC and a VASP licence, or a substantial open-code setup; not available |

## J. Conclusions to weaken, retain or remove

| v9 conclusion | Action |
|---|---|
| Uncertainty weak for non-lanthanide compounds | **Retain**; test on new data |
| Strain adds more than uncertainty | **Retain** for MACE-MP-0 at DFT geometries; test on new data and models |
| "uMLIP uncertainty … should be benchmarked …" in the abstract | **Retain as a recommendation**, not as a finding about uMLIPs in general |
| Uncertainty better than model strain for lanthanides | **Weaken** to unresolved, pending a larger sample |
| Uncertainty flags catastrophic failures (96% recall, 8% precision) | **Weaken and restate**: 183 of the 185 events are at 125–150 GPa, 2 at 100 GPa, none below. Pooling over 25–150 GPa hides this. Report by pressure and with precision–recall curves |
| Selective DFT | **State the negative result plainly**: 74.9% of structures for 80% of failures, against 80% at random. The failure definition (25 meV/atom) is met by 59–96% of compressed structures, so no score could save much at that threshold |
| Lanthanide rise robust to reference | **Keep the estimator caveat** wherever it is stated |

## New findings of this audit

- **N1.** Catastrophic events are confined to ≥ 100 GPa (by pressure: 2 / 67 / 116 at 100 / 125 / 150 GPa). Not stated in v9.
- **N2.** The per-structure predictions are missing from the public code release (see H).
- **N3.** The 25 meV/atom failure label saturates under compression, which limits every AUROC and selection result built on it. Budget analyses need thresholds at several severities.
