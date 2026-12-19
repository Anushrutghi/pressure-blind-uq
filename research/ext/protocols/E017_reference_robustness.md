# Protocol E017: reference alignment without the model in the loop

Status: **post hoc / sensitivity** (both label sets and v9's alignment results have been seen). Committed before this version is run.

- **Problem in v9:** offsets were fitted to d = e_MatPES − e_Alexandria, the difference of *MACE errors*. Since the two references use different relaxed geometries, d contains MACE's own energy response. An alignment fitted to it could absorb model error.
- **Fix:** fit the pure label difference h = (H_Alexandria − H_MatPES)/n on element fractions. No model output enters.
- **Primary estimator, named here:** Huber (ε = 1.35), per pressure. **Sensitivity:** least squares, least absolute deviation, Huber with ε = 3, Huber fitted at 25 GPa only. Reported whatever they show.
- **Out of sample, both directions:** fit on the E005 chemical systems, evaluate on E010; then the reverse. The two sets are disjoint.
- **Quality:** median absolute residual, its ratio to the unaligned spread, and the share of structures with residual < 25 meV/atom.
- **Outcome:** B(150) − B(25) of u_lat in N and L under each alignment; 95% grouped bootstrap, 1,000 resamples, seed 20261237.
- **Masking check:** correlation of the fitted offset with MACE's error against Alexandria. A strong correlation would mean alignment removes genuine model error.
