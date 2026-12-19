# External validation protocol

The protocol as frozen before any model output on the external data is `protocols/E014_external_validation.md` (git tag `protocol-E014-E018`, commit 2d39cf0). It is not repeated or edited here. Results: `EXTERNAL_VALIDATION_REPORT.md`.

| Required element | Where |
|---|---|
| Dataset, licence, checksum | `docs/DATA_PROVENANCE.md` |
| Overlap audit | Every chemical system in MPtrj or Alexandria-HP removed; 0 shared, asserted in `e014_sets.py` |
| Frozen configuration | Tag above; analysis code unchanged since (`git diff` empty at run time) |
| Single run | `logs/E014_analysis.log` |
| Reproducibility check | `audit/check_e014_e018.py`, written before the results |

**Deviations:** none in the primary analysis. One design flaw was found afterwards (tied infinite scores in V6 and the budget curves) and is reported, not repaired silently.
