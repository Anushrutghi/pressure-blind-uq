# Provenance of the frozen protocols

This public repository was created from the original working repository with a fresh git history. Large binary files and unrelated drafts were left out.

The pre-registrations were frozen as tags in the original repository. Times are Asia/Kathmandu (+05:45).

| Tag | Original commit | Time | What it froze |
|---|---|---|---|
| `protocol-v6` | `d0816c087e43` | 2026-12-16 13:17 | definitions, splits and confirmatory analyses (`definitions.md`, `configs/`) |
| `baseline-freeze` | `b720e6f8dd2f` | 2026-12-16 20:55 | baseline scores and detector coefficients (`results/stage2/freeze.json`) |
| `protocol-v7-E004` | `e7d99ab5f62f` | 2026-12-17 09:55 | calibration-transfer test (`research/protocol/PROTOCOL_v7_E004.md`) |
| `protocol-E007` | `525f6618216e` | 2026-12-17 13:39 | second-reference replication (`research/protocols/protocol-E007.md`) |
| `protocol-E011` | `cdc9fc1d3cd1` | 2026-12-17 17:10 | model-strain test (`research/protocols/protocol-E011.md`, `pbu/e011_model_strain.py`) |

**Verifying these times.** The full original history, including these tags, is kept as a git bundle (`pressure-blind-uq-full-history.bundle`) to be archived with the data. To inspect it:

```bash
git clone pressure-blind-uq-full-history.bundle full-history
cd full-history
git log --tags --simplify-by-decoration
```

**Hashes.** The SHA-256 of `definitions.md`, `configs/protocol.yaml` and the split file at the v6 freeze are recorded in the first line of `registry/runs.jsonl`.

**Redaction.** In the copied logs (`research/logs/E005_wbm.log`, `E010_run.log`, `E010_analysis.log` and `research/archive/E010_raw/E010_run.log`), local home-directory paths were replaced by `~` or `<repo>`. As a result, the checksum of `E010_run.log` in `research/archive/E010_raw/SHA256SUMS` no longer matches. Every other archived file is unchanged.
