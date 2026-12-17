# Protocol E011: is compression strain from the model's own relaxations a label-free warning signal?

Status: **pre-registered exploratory**. Committed and tagged (`protocol-E011`) before any relaxation is run.

**Motivation.** This test addresses the main criticism in research/V8_INDEPENDENT_REVIEW.md (Critical 1). In v8, strain S = 1 − V(P)/V(0) was computed from DFT-relaxed volumes, which a user would not have, and errors grow with it almost mechanically. E011 asks whether strain computed from the model's *own* relaxations keeps the advantage over native uncertainty.

**Disclosed prior knowledge.**
- On the full test split, DFT-volume strain beat u_lat (STEP4).
- In a timing test on three calibration materials (not in the sample below), one MACE-MP-0 relaxation at 150 GPa collapsed to V/V0 ≈ 0.21 and did not converge.
- No other model-relaxation outcome has been seen.

## 1. Sample
- **Source:** Alexandria **test-split** materials with labels at 0, 50, 100 and 150 GPa, at most one material per chemical system (the first in a seeded shuffle).
- **Size:** 120 non-lanthanide (N) and 120 lanthanide (L) materials, drawn with `numpy.random.default_rng(20261220)`.
- **Manifest:** written by the code before any relaxation and committed with the outputs.

## 2. Relaxation (label-free)
- **Model:** MACE-MP-0 medium (same checkpoint), float32, CPU.
- **Start:** the DFT 0 GPa structure. Assumption: an ambient structure is known, which is the usual high-pressure workflow.
- **Pressure sequence:** P = 0, 50, 100, 150 GPa in order, each starting from the previous relaxed geometry.
- **Optimizer:** ASE `FrechetCellFilter(scalar_pressure=P)` + FIRE, fmax = 0.02 eV/Å, at most 300 steps.
- **Recorded:** final volume per atom, steps, a convergence flag, and the final energy.
- **Failures:** non-converged results are kept, using the final volume. A failed calculation is recorded, never dropped.

## 3. Quantities
- **Model strain:** S_m(P) = 1 − V_m(P)/V_m(0). DFT strain S_d(P) as in v8.
- **Error label:** |ΔE| of MACE-MP-0 at the DFT geometry, the same label as the main paper.
- **Uncertainty:** u = u_lat_max at the DFT geometry, the same as the main paper. Scoring at the model's geometry is not part of E011.
- **Ranking statistic:** B(x, P) = within-pressure Spearman correlation of x with |ΔE|, at P ∈ {50, 100, 150}.

## 4. Primary decisions (two, one per stratum)
**G_s = mean_P [B(S_m) − B(u)]**, for s ∈ {N, L}.

- **Resampling:** 2,000 bootstrap resamples over materials (each material is its own chemical system); seed 20261221.
- **Multiplicity:** Bonferroni over the two decisions, giving one-sided α = 0.025 each, i.e. bounds at the 2.5% and 97.5% quantiles.
- **Verdicts:**
  - **"model strain better"** if the 2.5% bound is > 0;
  - **"u better"** if the 97.5% bound is < 0;
  - otherwise **"inconclusive"**.

**Power note.** With 120 materials per stratum, only differences of roughly ≥ 0.10 are expected to be resolvable. An inconclusive result is not evidence of equality.

## 5. Secondary (reported, no decisions)
- **S1.** Mean_P [B(S_d) − B(S_m)]: what is lost by using model rather than DFT volumes.
- **S2.** Spearman correlation of S_m with S_d at each P.
- **S3.** Convergence rate; the number of collapsed cells (V_m(P)/V_m(0) < 0.4); and their |ΔE| at the DFT geometry.
- **S4.** G_s excluding non-converged relaxations.
- **S5.** B(rank-average of S_m and u) − max(B(S_m), B(u)): a label-free combination with nothing fitted.

## 6. Interpretation rules
- **If model strain is better in a stratum,** the v8 claim "strain beats uncertainty" holds there in practice.
- **If it is inconclusive or u is better,** v8 must state that the strain advantage is shown only with DFT volumes, for that stratum.
- **Scope:** results apply to MACE-MP-0 only. The label remains at the DFT geometry.
