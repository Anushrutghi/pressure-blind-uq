# E013: do the MACE-MP-0 medium findings hold for other models and for an ensemble?

Status: pre-registered exploratory (tag `protocol-E013`); frozen analysis run once. Output `results/E013.json`. The post-hoc check is `e013_posthoc.py`.
Alexandria test split, 25–150 GPa: 21,840 structures, 3,193 chemical systems, no failed predictions. "Strain" uses DFT volumes.
Deviation: one scoring lane was restarted after a missing software package, before any CHGNet test output existed.

## Primary decisions (family-wise 5% over nine)

| Model, uncertainty | Class | u | strain | strain − u [adjusted interval] | Verdict |
|---|---|---|---|---|---|
| CHGNet, latent distance | N | 0.45 | 0.58 | +0.125 [+0.083, +0.167] | strain better |
| | L | 0.45 | 0.54 | +0.090 [+0.061, +0.118] | strain better |
| MACE small, latent distance | N | 0.31 | 0.46 | +0.145 [+0.083, +0.210] | strain better |
| | L | 0.41 | 0.39 | −0.028 [−0.063, +0.010] | inconclusive |
| MACE ensemble, spread | N | 0.51 | 0.46 | −0.046 [−0.091, −0.004] | **uncertainty better** |
| | L | 0.55 | 0.51 | −0.043 [−0.078, −0.007] | **uncertainty better** |

| Increment of u beyond strain, all structures | Estimate [adjusted interval] | Verdict |
|---|---|---|
| CHGNet | +0.004 [+0.002, +0.007] | small |
| MACE small | +0.055 [+0.040, +0.071] | meaningful |
| MACE ensemble | +0.101 [+0.084, +0.119] | meaningful |
| (MACE medium, comparison) | +0.047 [+0.034, +0.060] | small |

## What this means
1. **The v9 headline holds for latent distance, not for uncertainty in general.** Strain beats latent distance for non-lanthanides in all three models tested.
2. **The ensemble spread beats strain**, modestly, and adds twice as much beyond it as any latent distance. v9's conclusion must be narrowed.
3. **"Uncertainty is weak for non-lanthanides" is specific to MACE medium and, less so, small.** CHGNet's latent distance reaches 0.45 there, though it adds almost nothing beyond strain.
4. **Extreme errors.** The ensemble spread catches essentially all of the worst 1% at ≥ 100 GPa in its top decile, against 57–62% for strain. Latent distance catches 97–100% for MACE medium but only 62–78% for MACE small, and for CHGNet strain does better. **The catastrophic-failure result of v9 does not generalise across models.**

## Post-hoc check: why does the ensemble win?
If one member blows up, it raises both the spread and the error of the mean. Judging each model with the disagreement of the **other two** only:

| Judged model | strain | other two disagree | full spread (includes the judged model) |
|---|---|---|---|
| small | 0.42 | 0.31 | 0.45 |
| medium | 0.48 | 0.34 | 0.52 |
| large | 0.42 | 0.34 | 0.60 |

- The disagreement of the other models is **worse than strain** in every case and class.
- So the ensemble does not recognise "hard structures" better than strain. It works by showing when *this* model departs from the others.
- That is legitimate and usable, because a user has all members. It is not evidence that ensemble spread measures an intrinsic difficulty of the structure.
- With medium judged alone, the advantage of the full spread is small (+0.02 to +0.06), and for N its interval includes zero.

## Limits
- All models here were trained on MPtrj. Training-data diversity is untested.
- Three members of different sizes; not a deep ensemble with matched architectures.
- The ensemble costs three evaluations. Labels and split are reused.
- Not run: SevenNet, PET-MAD, GRACE, MatterSim ensembles. No compatible environment or independent training set was set up here.
