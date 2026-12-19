# E015: selective DFT at fixed budgets

Status: **exploratory** (stored predictions, reused Alexandria test split). The same comparison is pre-specified as secondary in E014 on unseen data; see the external section below.
Code `e015_e016.py`, output `results/E015_E016.json`. 3,640 materials per pressure, 3,193 chemical systems, 25–150 GPa.

**Setup.** At each pressure, structures are ranked by a score and the top fraction is sent to DFT. Metrics are averaged over pressures with at least 5 events. Fitted scores use the calibration split only. Intervals: 95%, 300 resamples of chemical systems. Random selection needs 80% of structures to catch 80% of failures.

## MACE-MP-0: share of structures needed to catch 80% of failures

| Failure definition | Events | Prevalence | u | strain (DFT volumes) | lookup (needs labels) | u + strain |
|---|---|---|---|---|---|---|
| > 25 meV/atom | 18,386 | 84% | 0.78 | 0.77 | 0.77 | 0.77 [0.76, 0.77] |
| > 100 meV/atom | 12,220 | 56% | 0.70 | 0.69 | 0.64 | 0.65 [0.63, 0.66] |
| > 1 eV/atom (≥ 75 GPa) | 2,527 | 17% | 0.35 | 0.35 | 0.37 | **0.31 [0.24, 0.33]** |
| worst 5% at each pressure | 1,092 | 5% | 0.23 | 0.33 | 0.23 | **0.21 [0.19, 0.23]** |
| > 10 eV/atom (125–150 GPa) | 185 | 2.5% | **0.05 [0.04, 0.06]** | 0.12 | 0.06 | 0.06 |

## ORB-v3

| Failure definition | u | strain | lookup | u + strain |
|---|---|---|---|---|
| > 100 meV/atom | 0.81 | 0.73 | **0.51** | 0.70 |
| worst 5% | 0.77 | 0.44 | **0.20** | 0.40 |

## Findings
1. **No useful saving at 25 meV/atom.** Most compressed structures exceed it, so every method sits within 3 points of random. This is a property of the threshold, not only of the scores.
2. **Savings appear only for severe errors.** For errors above 1 eV/atom, u + strain beats strain alone by 3–6 points of budget.
3. **Uncertainty's clearest use is the extreme tail** of MACE-MP-0. Precision in the top decile is 24% at the two pressures where such errors mostly occur. The 8% in v9 averages over pressures with no events.
4. **ORB-v3's confidence head has no selection value for energy errors.** A composition lookup does, but it needs DFT labels at that pressure.
5. A composition-only compression estimate (no DFT, no model) is no better than random.

## External data (E014, OpenCSP; secondary, with post hoc random tie-breaking)

Share of structures needed to catch 80% of failures (random: 80%):

| Failures | Events | Prevalence | Latent distance | Model strain | Ensemble spread | Missing-element flag, then ensemble |
|---|---|---|---|---|---|---|
| > 100 meV/atom | 3,679 | 74% | 0.76 | 0.82 | 0.78 | 0.75 |
| > 1 eV/atom | 645 | 13% | 0.70 | 0.95 | 0.77 | **0.47** |
| Worst 5% per bin | 250 | 5% | 0.88 | 0.96 | 0.65 | **0.50** |

- **The savings seen on Alexandria (0.21–0.35 for severe errors) do not transfer.** Strain and latent distance do no better, and often worse, than random for the worst 5%.
- The only sizeable saving comes from first sending structures with an element missing from the latent reference, then ranking by ensemble spread. This rule was made **after** seeing the data and needs a prospective test.

## Cost
Uncertainty or strain scoring costs about 0.3–0.7 s per structure on a laptop CPU. No DFT timings are available for these structures, so savings are given as fractions of structures, **not** CPU hours. Larger cells cost more DFT time, and that is not accounted for.

## Limits
One dataset, reused split, post-hoc thresholds. Strain uses DFT volumes, which a user does not have; E014 and E018 test a model-only version.
