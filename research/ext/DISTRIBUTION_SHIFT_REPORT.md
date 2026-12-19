# Distribution shift: what changed between the datasets, and what broke

A synthesis of E010, E014, E017 and E018. No new computation.

| Kind of shift | Test available | Strain | Latent distance | Ensemble spread | Calibration |
|---|---|---|---|---|---|
| Pressure (0–150 GPa, same materials) | Alexandria | works from 50 GPa | weak in N, moderate in L | works | breaks unless fitted at each pressure |
| DFT reference (same materials) | WBM-MatPES | works (N) | ranking agrees after label alignment | not tested | breaks (38–84% for nominal 90%) |
| Unseen chemical systems, same generator | Alexandria systems absent from MPtrj | works (0.42 / 0.46) | 0.20 / 0.41 | not tested | not tested |
| New generator, chemistry, cell size and reference together | OpenCSP | **fails** (−0.05) | 0.36, mostly missing elements | 0.21; 0.31 without noble gases | breaks (constant width 26–78%) |
| Elements barely covered by training data | OpenCSP noble gases | fails | works as a yes/no flag | misses shared ignorance | – |

## Conclusions
1. Signals respond to different shifts. Strain follows compression, latent distance follows missing chemistry, and ensemble spread follows model disagreement.
2. Calibration broke under every shift tested. It belongs to one combination of model, pressure, reference and structure type.
3. The OpenCSP shift changes several things at once. Unseen chemistry alone and residual forces were ruled out as explanations for the failure of strain; structure generation, cell size and DFT settings were not separated.

## A clean next test
Take about 200 OpenCSP materials, relax them with DFT at 0 GPa, and compress them in steps as in Alexandria, with one set of DFT settings. If strain works there, structure generation is the cause. This needs HPC access.
