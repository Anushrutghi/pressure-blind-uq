# E017: DFT reference dependence

Status: **post hoc sensitivity**. Protocol `protocols/E017_reference_robustness.md`, committed before this version ran. Code `e017.py`, output `results/E017.json`.

## What was wrong in v9
v9 fitted per-element offsets to the difference of MACE's *errors* against the two references. Because the references use different geometries, that difference contains MACE's own response. Fitted that way, the lanthanide conclusion depended on the estimator: +0.25 with Huber, +0.03 with least squares.

Here offsets are fitted to the DFT labels alone. No model output enters.

## Result: change in u_lat ranking from 25 to 150 GPa

| | Alexandria labels | MatPES, raw | Huber (primary) | Least squares | LAD | Huber ε = 3 | Huber at 25 GPa only |
|---|---|---|---|---|---|---|---|
| N, fit E005 → test E010 | −0.02 [−0.10, 0.05] | +0.25 | **−0.04 [−0.12, 0.03]** | −0.08 [−0.16, −0.01] | −0.04 | −0.08 | −0.06 |
| N, fit E010 → test E005 | +0.04 [−0.03, 0.12] | +0.35 | **0.00 [−0.08, 0.07]** | −0.06 [−0.13, 0.02] | 0.00 | −0.07 | −0.02 |
| L, fit E005 → test E010 | +0.33 [0.26, 0.39] | +0.31 | **+0.27 [0.22, 0.32]** | +0.28 [0.22, 0.33] | +0.27 | +0.28 | +0.28 |
| L, fit E010 → test E005 | +0.32 [0.25, 0.39] | +0.30 | **+0.32 [0.26, 0.38]** | +0.32 [0.26, 0.38] | +0.32 | +0.32 | +0.33 |

## Findings
1. **The lanthanide rise does not depend on the estimator** once the model is out of the fit. This replaces the v9 caveat.
2. **The non-lanthanide rise under raw MatPES labels is an offset artefact** under every estimator.
3. **The offsets generalise.** Median residual on unseen chemical systems (Huber): non-lanthanide 5 → 12 meV/atom from 25 to 150 GPa, against a raw spread of 39 → 45; lanthanide 25 → 90–97, against 460–490 → 700–710.
4. **Reference uncertainty for lanthanides remains large.** About 90 meV/atom at 150 GPa cannot be removed by element offsets, several times the energy differences that decide phase stability.
5. **Masking check:** the fitted offset correlates with MACE's Alexandria error at 0.04–0.16 for N and 0.06–0.25 for L. Small, but not zero for lanthanides at high pressure.

## Limits
Both references are PBE. Neither is ground truth for 4f electrons. A third reference (DFT+U, hybrid functional or all-electron) needs HPC access and is not available.
