# E019/E020: prospective test of the flag-then-ensemble rule

Protocol: `protocols/E019_prospective_rule.md`, tag `protocol-E019`, committed before any model output. Result: `results/E019.json`. The frozen analysis ran once. `audit/check_e019.py`, written before the result was read, imports no project code and reproduces all five estimates.

**Rule:** structures containing an element that the latent reference barely covers come first; the rest are ordered by the energy spread of three MACE-MP-0 models.
**Data:** 5,000 OpenCSP chemical systems not used before: 2,500 absent from MPtrj (U) and 2,500 present (K). No failed predictions, none dropped.

| ID | Statement | Estimate | Adjusted interval | Verdict |
|---|---|---|---|---|
| R1 | Rule beats latent distance in U | +0.101 | [0.062, 0.138] | supported |
| R2 | Rule beats latent distance in K | +0.062 | [0.011, 0.111] | supported |
| R3 | Ensemble beats latent distance where nothing is flagged | +0.115 | [0.074, 0.162] | supported |
| R4 | Share of structures needed to find 80% of the worst 5% (random: 0.80) | 0.403 | [0.329, 0.529] | supported |
| R5 | Covering the missing elements lowers the latent correlation in U | +0.477 | [0.413, 0.538] | supported |

R1, R2 and R4 are supported, so the rule counts as validated **on OpenCSP**.

## What limits this result
- The overall correlation is moderate: 0.418 for the rule, 0.259 for the ensemble, 0.332 for latent distance.
- **The rule is poor at finding the very worst errors with a small budget.** At 10% of structures it finds 8% of the worst 1%, while ensemble spread alone finds 62%. Flagged structures use up the budget (13.4% are flagged), and within them nothing ranks errors (ensemble −0.04).
- Finding 80% of the worst 5% still needs 40% of the DFT calculations.
- In K almost nothing is flagged (0.1%), so there the rule is simply the ensemble.
- Same generator and DFT reference as E014, where the rule was found. This is new chemistry, not a new dataset; E024 tests that.
