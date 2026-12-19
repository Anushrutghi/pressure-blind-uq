# 4. Baseline evaluation

On Alexandria the energy error of MACE-MP-0 medium grows from 31 meV/atom at 0 GPa to 2,018 meV/atom at 150 GPa. Compression strain alone ranks these errors at 0.48, latent distance at 0.38 and ensemble spread at 0.52 (within-pressure Spearman; 21,840 compressed test structures).

- **The type of signal matters more than the model.** In the pre-registered comparison E013, strain beat latent distance in three of four tests (CHGNet and MACE small, each for lanthanide and non-lanthanide compounds), and ensemble spread beat strain in both classes.
- **Energy and force uncertainty are not interchangeable.** ORB-v3's confidence head ranks its force errors at 0.58 and its energy errors at −0.01. At DFT-relaxed geometries the DFT forces are nearly zero, so the force error is almost the model's own predicted force, which a user can read directly.
- **Lanthanide compounds are not an exception.** An earlier claim of this project, that latent distance is the better warning for them, failed a larger pre-registered test (E018; strain better by 0.10 [0.07, 0.14]) and is withdrawn.

# 5. External validation

## 5.1 Statements from one benchmark did not transfer

Seven statements taken from Alexandria were fixed in advance and tested on 5,000 OpenCSP structures from chemical systems absent from both MPtrj and Alexandria (E014).

**Table 4.** Pre-registered external test. Differences in mean within-bin Spearman correlation unless stated; intervals adjusted for seven decisions.

| ID | Statement | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| V1 | Latent distance is weak (< 0.30) for non-lanthanide compounds | correlation 0.38 [0.33, 0.43] | **contradicted** |
| V2 | Strain beats latent distance, non-lanthanide | −0.44 [−0.52, −0.35] | **contradicted** |
| V3 | Latent distance beats strain, lanthanide | strain − latent −0.40 [−0.48, −0.32] | supported |
| V4 | Latent distance adds meaningfully beyond strain | +0.33 [0.28, 0.38] | supported |
| V5 | Strain beats latent distance for force errors | −0.22 [−0.27, −0.16] | **contradicted** |
| V6 | Latent distance catches more of the worst 1% than strain | recall −0.06 [−0.18, +0.02] | inconclusive |
| V7 | Ensemble spread beats latent distance | −0.15 [−0.20, −0.10] | **contradicted** |

Strain, the strongest simple signal on Alexandria, had no value on OpenCSP (−0.05). V6 was uninformative by design: a quarter of the structures share an infinite latent distance, and the frozen code gives ties their average rank, so none of them could enter the top decile.

## 5.2 Does uncertainty identify failure, or unfamiliar chemistry?

Mostly the second, for latent distance. He, Ne, Ar and Kr occur in fewer than 200 of 1.58 million MPtrj frames each and in none of the 5,000 reference frames. Structures containing them receive an infinite latent distance. They make up 25% of the external sample, and their median error is 0.56 eV/atom against 0.18 for the others.

- A yes/no flag for a missing element ranks errors at 0.39, slightly better than the full latent distance (0.36).
- Without these structures, latent distance falls to 0.14 [0.11, 0.18] and ensemble spread becomes the best signal at 0.31.
- The ensemble has the opposite weakness. Its members share their training data and can agree on a wrong answer for an element that none of them has seen.

This analysis was made after the result was known. It suggested a rule: **recompute structures that contain a missing element first, then rank the rest by ensemble spread.**

## 5.3 The rule held on new chemical systems

We froze the rule and five predictions and tested them on 5,000 further OpenCSP systems, half of them absent from MPtrj (group U) and half present (group K).

**Table 5.** Pre-registered prospective test of the warning rule (E019). Intervals adjusted for five decisions.

| ID | Statement | Estimate [adjusted interval] | Verdict |
|---|---|---|---|
| R1 | Rule beats latent distance, systems absent from training | +0.10 [0.06, 0.14] | supported |
| R2 | Rule beats latent distance, systems present in training | +0.06 [0.01, 0.11] | supported |
| R3 | Ensemble beats latent distance where no element is missing | +0.12 [0.07, 0.16] | supported |
| R4 | Structures needed to find 80% of the worst 5% (random: 0.80) | 0.40 [0.33, 0.53] | supported |
| R5 | Adding the missing elements to the reference lowers the latent correlation in U | +0.48 [0.41, 0.54] | supported |

R5 supports the diagnosis of Section 5.2 by intervention. When 1,934 MPtrj frames containing the rare elements were added to the reference, the correlation of latent distance in group U fell from 0.36 to −0.11, although the potential itself did not change.

**The rule has a clear weakness.** Its first picks are all structures with a missing element, and within that group no signal ranks errors (ensemble spread −0.04). With 10% of structures sent to DFT it finds 8% of the worst 1%, whereas ensemble spread alone finds 62%. The rule suits large budgets, and the ensemble suits small ones. This motivated the framework of Section 9.

# 7. Calibration under shift

**Table 7.** Nominal 90% split-conformal intervals for the energy error of MACE-MP-0 medium (E022, exploratory). The worst subgroup is the lowest coverage over pressure and chemistry groups with at least 50 structures. Half-widths in eV/atom.

| Calibrated on → applied to | Interval | Coverage | Worst subgroup | Median half-width |
|---|---|---|---|---|
| Alexandria → Alexandria | One width | 0.90 | 0.55 | 0.98 |
| | By pressure and chemistry | 0.90 | 0.89 | 0.64 |
| | By pressure, scaled by latent distance | 0.90 | 0.86 | 0.39 |
| Alexandria → OpenCSP | One width | 0.74 | 0.60 | 0.41 |
| | By pressure and chemistry | **0.54** | 0.22 | 0.21 |
| | By chemistry, scaled by latent distance | 0.83 | 0.75 | 0.50 |
| OpenCSP → new OpenCSP systems | One width | 0.93 | 0.84 | 1.19 |
| | By missing element, scaled by ensemble spread | 0.91 | 0.86 | 0.68 |

- **Average coverage hides failing groups.** One width reaches 90% on Alexandria overall and 55% in its worst group.
- **Finer calibration repairs this and transfers worse.** Conditioning on pressure and chemistry lowers coverage on OpenCSP from 74% to 54%.
- **No variant reached 90% on OpenCSP without labels from OpenCSP.**
- **A small local sample restores coverage.** With 200 labelled OpenCSP structures the mean coverage over 100 draws is 0.90, and 95% of draws exceed 0.87. With 50 labels, 95% of draws exceed 0.83.
- **Sequential adaptation works when labels keep arriving.** In a simulated switch from Alexandria to OpenCSP, a fixed interval stays at 0.74, while adaptive conformal inference [32] returns to 0.90. It needs a DFT label for every structure, so it monitors a workflow and does not save calculations.
- **Correct intervals are wide.** Half-widths near 0.7 eV/atom or more on OpenCSP are of no use for ranking stable phases.

The coverage guarantee of conformal prediction assumes exchangeability. The transfers from Alexandria to OpenCSP violate it, and we claim no guarantee for them.

**Earlier results, pre-registered after exploration.** Calibration at pressures absent from the calibration set (E004) reached its criterion for MACE-MP-0 medium (coverage 0.921) and missed it for ORB-v3. Intervals did not transfer between two PBE references for the same materials (coverage 38–84%).
