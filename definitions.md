# Definitions and frozen protocol (protocol v6)

> These definitions are frozen. They change only if a Stage 0 gate fails, and every change is logged in `limitations_log.md` with its date and reason. Pre-registration is a tagged git commit, `protocol-v6`, made before Stage 2.

## 1. Notation
- Structures are i, pressure bins b, models m, and variants k (seeds or ensemble members).
- **Residual:** r_{m,k,i} = f_{m,k}(x_i) − y_i, for energy per atom, force components or stress components.
- Signed and squared residuals are always reported.
- Variances are population variances, with each structure weighted equally.

## 2. Uncertainty sources (never substituted for one another)
| Symbol | Definition | Limitation |
|---|---|---|
| V^seed | Variance across K = 5 heads or last layers retrained with different seeds on a **frozen backbone** | This is not the variance of retraining the whole model, which would need pretraining-scale compute |
| V^ens | Disagreement among members of the model's own native ensemble | Only available for some models |
| u^lat | Single-pass latent estimate: LLPR, latent distance or a CALM-style grade | Model-specific scale |

## 3. Within-model hierarchical decomposition
With r̄_{m,i} = mean_k r_{m,k,i}:

  MSE_m(b) = [mean_i r̄_{m,i}]²  +  Var_i(r̄_{m,i})  +  mean_i Var_k(r_{m,k,i})

| Term | Name |
|---|---|
| [mean_i r̄_{m,i}]² | Global bias² |
| Var_i(r̄_{m,i}) | Structure-specific systematic error |
| mean_i Var_k(r_{m,k,i}) | Variant variance |

- The decomposition is computed separately for V^seed variants and for V^ens members.
- **Unit test:** the three terms must sum to the MSE to within 1e-10 (relative).
- **Blindness index:** B_m(b) = Spearman(u_{m,i}, |r̄_{m,i}|) within bin b.

## 4. Shared error across architectures
- Write r̄_{m,i} = c_i + e_{m,i}, where c_i = mean_m r̄_{m,i}.
- **Shared fraction:** S_b = Var_i(c_i) / mean_m Var_i(r̄_{m,i}).
- 95% confidence intervals come from a grouped bootstrap: 2,000 resamples, resampled by material group.
- S_b is reported separately for model pairs with **disjoint training data** and for pairs that share training data.
- *Interpretation note (2026-12-16, no method change):* S_b = 1 for identical errors, **1/M for independent errors**, and 0 for perfectly anti-correlated errors. Absolute values are read against the 1/M floor.

## 5. Compression dependence and reference uncertainty
- **Compression dependence:** the partial Spearman correlation of |r̄| with δ_max, controlling for coordination change, chemical novelty and atoms per cell.
- **u_DFT:** the numerical uncertainty of the reference, taken from the convergence and pseudopotential audit. It is reported separately and never folded into model error.

## 6. Compression-novelty signal C
1. **Reference distances.** For each element pair (a,b), q_ab is the 1st-percentile interatomic distance (within 6 Å) in the model's training set.
   - MPtrj and OMat24/sAlex are public.
   - MatterSim's training data is not public, so its proxy reference is the union of MPtrj and Alexandria. This is flagged in every result.
   - If a pair has fewer than 50 samples, use q_ab = 0.9 × (r_cov,a + r_cov,b).
2. **Per-atom shortfall:** δ_i = max over neighbours j (d_ij < 6 Å) of max(0, 1 − d_ij / q_ab).
3. **Per structure:** δ_max = max_i δ_i, and δ_mean = mean_i δ_i.
4. **Combined score:**
   C = σ(β₀ + β₁·z(log u^lat) + β₂·z(δ_max) + β₃·z(log u^lat)·z(δ_max)).
   - Fitted by logistic regression on the calibration split only.
   - Target: F-abs, energy at 25 meV/atom.
5. **Pre-registered ablations:** δ only; u^lat only; C without the interaction term; C plus coordination change.

### Fitting settings (S2)
| Setting | Fit | Allowed claim |
|---|---|---|
| T1 | Per model | Adaptability |
| T2 | Pooled across models | Shared signal |
| T3 | Leave one architecture out; z replaced by rank normalization on unlabeled structures | Zero-shot transfer (R4) |

### Sensitivity grid (S5), reported in full and never used to choose settings
| Parameter | Primary | Sensitivity values |
|---|---|---|
| Distance percentile for q_ab | 1st | 0.5th, 2nd, 5th |
| Neighbour radius | 6 Å | 5, 7 Å |
| Minimum pair samples | 50 | 30, 100 |
| Fallback factor | 0.9 | 0.85, 0.95 |

The result is **robust** if its sign and significance hold in at least 80% of grid cells.

## 7. Decision-aware uncertainty
- **Enthalpy:** H = E + PV.
- **For a same-composition pair (A, B) at pressure P:** ΔH = H_A − H_B.
- **Variance:** Var(ΔĤ) = Var(Ĥ_A) + Var(Ĥ_B) − 2·Cov(Ĥ_A, Ĥ_B).
  - Computed empirically from paired variants (seed, ensemble or committee).
  - Single-pass methods report two separate approximations:
    - (a) Cov = 0;
    - (b) a correlation taken from the cosine similarity of the two structures' latent representations.
  - If neither approximation is defensible, report "not available."
- **Reference uncertainty of the difference, u_ΔH,DFT:**
  - In the audit subset, recompute ΔH across a convergence series (cutoff, k-mesh, pseudopotential hardness) using *matched* settings for A and B, and take the spread. Add the PV term's uncertainty using volume uncertainty from stress convergence.
  - For pairs outside the subset, use the 95th percentile of the audit spreads in that pressure bin.
- **Exclusion:** pairs with |ΔH_DFT| < 2·u_ΔH,DFT are "too close to call." They are excluded and counted.

## 8. Stress convention
- **Internal convention:** ASE, tension-positive, so P = −Tr(σ)/3. Every source is converted when loaded.
- **Unit test:** a cell compressed isotropically by 5% must give P > 0 for every model and every reference source.
- **Reported separately:** |ΔP|, ‖Δσ_dev‖_F (with σ_dev = σ + P·I) and ‖Δσ‖_F.

## 9. Failure definitions (independent of each other)
- **F-abs:** |r_E| > τ_E, |r_F| > τ_F or |ΔP| > τ_P.
  - Pre-registered sweep: τ_E from 5 to 100 meV/atom, τ_F from 0.05 to 1 eV/Å, τ_P from 0.5 to 10 GPa.
  - **Primary threshold:** τ_E = 25 meV/atom.
- **F-dec:** sign(ΔĤ) ≠ sign(ΔH_DFT), among pairs that are not too close to call.
  - Variants: single-point (all pairs) and model-relaxed (a subset).

## 10. Experiments
| ID | What | Allowed claim |
|---|---|---|
| E1 | Fixed-topology compression | Mechanism only; never generalized to real materials |
| E2 | Relaxed structures at each pressure | Main results |
| E3 | Polymorph pairs (≈ 205 pairs, ≈ 175 groups, × 7 pressures) | R3 — **descriptive case study** (decision (a), 2026-12-16) |

## 11. Evaluation protocol
- **Splits:** grouped by chemical system — calibration 40%, validation 20%, test 40%. A material group never spans two splits.
- **Primary metric:** test AUROC for F-abs at the primary threshold, per model.
- **Secondary metrics:** AUPRC, the sweep curves, Spearman, ENCE, coverage and F-dec AUROC.
- **Baseline choice:** the best baseline is chosen on validation by the primary metric and **frozen** before the test split is opened.
- **Test split:** opened once, and its first access is logged in the registry.
- **Coverage:** empirical cross-system coverage is the primary report. A formal guarantee is claimed only for within-system splits, with the exchangeability assumption stated.
- **Common treatment:** every UQ method outputs a scalar risk score and goes through the same grouped conformal wrapper on identical splits. The information each method uses and its overhead are reported.

## 12. Confirmatory tests (S4)
| Result | Test |
|---|---|
| R1 | Monotonic trend of S_b over pressure bins (Spearman over bins; grouped bootstrap), on disjoint-training-data pairs |
| R2 | ΔAUROC(C − frozen baseline), one-sided, per model; Holm across models |
| R3 | **Not confirmatory** (E3 pairs gate failed; decision (a)). Reported descriptively: F-dec AUROC for ΔH-level vs. per-structure scores and vs. POPS, with grouped-bootstrap 95% CIs, per pressure. No p-values, and not in any Holm family |
| R4 | ΔAUROC under T3; Holm |
| S1 | Specificity: [gain of C over u^lat on E1/E2 failures] − [gain on NC2/NC3/NC5], grouped bootstrap |

- **Generalization claim:** requires at least 4 of 5 models significant after Holm correction.
- **Falsification:** R2 counts as falsified if at least 2 of 5 models have a confidence interval that includes 0.
- **Secondary analyses** are listed in §11. Everything else is labeled exploratory.

## 13. Negative controls (S1)
| Control | Description |
|---|---|
| NC1 | δ_max permuted within each pressure bin × chemical system (1,000 permutations) |
| NC2 | Novel chemistry at 0–5 GPa with δ_max ≈ 0 |
| NC3 | Coordination change without compression |
| NC4 | Naturally short bonds that are within the training distribution (expect δ ≈ 0) |
| NC5 | Non-compression out-of-distribution structures (high-temperature MD at 0 GPa) |
| NC6 | u^lat alone |
