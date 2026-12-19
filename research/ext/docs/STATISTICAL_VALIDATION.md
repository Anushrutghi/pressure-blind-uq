# Statistical validation

Performed by an AI assistant with separately written code. It is not human review.

| Check | Outcome |
|---|---|
| v9 headline numbers recomputed from raw outputs without project code | All reproduced (`audit/independent_recompute.json`) |
| Chemical systems shared between Alexandria splits | 0 |
| OpenCSP test systems present in MPtrj or Alexandria-HP | 0 (asserted in `e014_sets.py`) |
| Existing unit tests | 23 passed (before the extension; not extended to the new scripts) |
| Synthetic dry runs of the E013, E014 and E018 analysis code | Passed before real data were used; synthetic data only |
| New scorer against stored predictions | Agree to about 1e-6 eV/atom on 10 structures |
| E014 point estimates V1, V2, V3, V6, V7, independent script written before the results | All within 0.006 of the frozen analysis |
| E014 V4 and V5, second independent script (written after the results) | Reproduced to four decimals (`audit/check_v4_v5.json`) |
| E018 point estimates, N and L | Reproduced to four decimals (`audit/check_e014_e018.json`) |

## Design safeguards
- Protocols, code and thresholds were committed and tagged before outcomes existed: `protocol-E013`, `protocol-E014-E018`.
- Scoring never read labels. Each frozen analysis ran once.
- Family-wise control: Bonferroni within each protocol (9, 7 and 2 decisions). There is **no** correction across protocols.
- Resampling by chemical system throughout.

## Weak points
- The Alexandria test split has been used repeatedly (E001–E018). Only E014 is free of this.
- Intervals for fitted scores are conditional on the fitted maps and offsets. Offset uncertainty is not propagated; estimator sensitivity is reported instead.
- V6 was flawed by tied infinite scores and cannot be interpreted.
- The independent scripts were written by the same AI assistant.
- The decisive explanation of E014 (noble gases) is post hoc. It needs its own prospective test.
- The bootstrap intervals of v9 were not re-run.
