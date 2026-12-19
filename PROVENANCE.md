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
| `protocol-E013` | `c3c22affb85e` | 2026-12-18 10:06 | further models (`research/ext/protocols/E013_model_generalization.md`) |
| `protocol-E014-E018` | `2d39cf0ddd0a` | 2026-12-18 10:30 | external validation and lanthanide test (`E014_external_validation.md`) |
| `protocol-E019` | `289b7b6ec0c8` | 2026-12-18 18:31 | warning rule (`E019_prospective_rule.md`) |
| `protocol-V11` | `59239c60a0e1` | 2026-12-18 19:53 | E021–E026 (`V11_protocol.md`) |
| `protocol-V11-A1` | `0e767d8cef62` | 2026-12-18 20:09 | overlap sensitivity (`V11_amendment_1.md`) |
| `protocol-V11-A2` | `864dca7fbad7` | 2026-12-18 20:40 | E027 (`V11_amendment_2.md`) |
| `protocol-V11-A3` | `b9101e0f2f95` | 2026-12-19 10:19 | E028 (`V11_amendment_3.md`) |

The bundle named below was made for version 9. It does not contain the tags from `protocol-E013` on; a new bundle is needed for them.

**Verifying these times.** The full original history, including these tags, is kept as a git bundle (`pressure-blind-uq-full-history.bundle`) to be archived with the data. To inspect it:

```bash
git clone pressure-blind-uq-full-history.bundle full-history
cd full-history
git log --tags --simplify-by-decoration
```

**Hashes.** The SHA-256 of `definitions.md`, `configs/protocol.yaml` and the split file at the v6 freeze are recorded in the first line of `registry/runs.jsonl`.

**Redaction.** In the copied logs (`research/logs/E005_wbm.log`, `E010_run.log`, `E010_analysis.log` and `research/archive/E010_raw/E010_run.log`), local home-directory paths were replaced by `~` or `<repo>`. As a result, the checksum of `E010_run.log` in `research/archive/E010_raw/SHA256SUMS` no longer matches. Every other archived file is unchanged.

In `research/ext/`, home-directory paths in logs and one helper script were replaced in the same way. Internal working notes (progress log, self-assessments, early drafts) were left out.
