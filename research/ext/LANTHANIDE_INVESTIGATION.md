# E018: is uncertainty the better warning for lanthanide compounds?

Status: pre-registered, informed by E011, on the reused Alexandria test split (tag `protocol-E014-E018`). Frozen analysis run once; both primary estimates reproduced by an independent script.
3,193 materials (one per chemical system) at 50, 100 and 150 GPa. Strain comes from the model alone (isotropic scaling, no relaxation, so no collapsed cells). 23 of 9,579 solutions hit the volume limit and are kept.

## Primary result

| Class | Materials | Strain − latent distance [adjusted interval] | Verdict | E011 (120 materials per class) |
|---|---|---|---|---|
| Non-lanthanide | 1,416 | +0.21 [0.14, 0.27] | strain better | +0.23 [0.06, 0.39] |
| Lanthanide | 1,777 | **+0.10 [0.07, 0.14]** | **strain better** | −0.17 [−0.31, −0.04] |

**By the rule fixed in advance, the v9 claim that uncertainty is the better warning for lanthanide compounds is withdrawn.** E011 is explained by its strain measure. The model's own relaxations agreed with DFT strain at only 0.77 for lanthanides at 150 GPa, and some collapsed. The isotropic measure agrees at 0.93.

## Secondary results
- **Not driven by one element.** Leaving out any lanthanide gives +0.09 to +0.11. Single-element estimates range from −0.04 (Ce, Eu) to +0.18 (Dy), without intervals.
- **It depends on element-level offsets.** After removing per-element offsets in MACE's error (fitted on the calibration split), the lanthanide difference becomes −0.04 [−0.07, −0.01] and the non-lanthanide one +0.06 [−0.002, 0.11]. Part of strain's advantage is therefore element-dependent bias that strain tracks. This softens the primary result but was not the primary label.
- **Error growth since 0 GPa:** strain leads in both classes, +0.39 [0.33, 0.45] and +0.14 [0.11, 0.18].
- **Rarity of the rarest element** in the latent reference has almost no value (−0.17 to +0.10).

## Outside Alexandria
On OpenCSP, latent distance beats model strain for lanthanides (E014, V3: −0.40 [−0.48, −0.32]; −0.09 [−0.15, −0.04] post hoc without noble gases). The direction depends on the dataset, so **no general statement about lanthanides is justified.**

## Not resolved
- Whether the large lanthanide errors are errors of the model or of the PBE reference. The two references still disagree by about 90 meV/atom at 150 GPa after alignment (E017).
- Realistic next step: 30–50 lanthanide compounds at 0 and 100 GPa with DFT+U and a second functional, and all-electron checks for a few. This needs HPC access.
