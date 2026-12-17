# Protocol deviations — E007 (registry E010)

**Frozen protocol:** `research/protocols/protocol-E007.md`, commit `525f6618216ed7ff91c90ae8fd6b09ad0a399a24` (annotated tag `protocol-E007`, 2026-12-17 13:39:07 +0545).

## Before execution (recorded 2026-12-17, during the run, before any outcome was accessed)

| # | Item | Deviation? | Detail |
|---|---|---|---|
| D0.1 | Experiment ID | Naming only | The user requested "E007". E007 was already the registry ID of the selection audit, so the experiment is registered as E010. File names follow the user's request. |
| D0.2 | Directory name | Naming only | The user asked for `research/protocols/`. Older protocols live in `research/protocol/` (singular). The new directory was created as requested; older protocols were not moved or modified. |
| D0.3 | Code check before freezing | Disclosed in protocol §8 | The analysis code was run once on E005 test-chemsys data (outcomes already known) to check execution and runtime. Result: no errors, about 10 min. Only the metadata, the cell counts and the absence of NaN in the primary outputs were inspected. Output is in the scratchpad, not used as evidence. |
| D0.4 | Version recording | Fixed before freezing | `_versions()` failed for pymatgen (no `__version__`). It now uses `importlib.metadata`. This was fixed before the protocol commit, so it is not a deviation from the frozen code. |

## During and after execution

(Entries are added below as they occur. Original and corrected results are both reported for any change.)

## Execution safeguards (procedural commitments, added 2026-12-17 during the run, before any outcome was accessed)

These do not change the frozen protocol. They constrain the analyst. The author priority is: the credibility of the experiment comes before the reputation of the hypothesis under test.

**Conflict of interest, disclosed.** The hypothesis tested here (audit finding C2) was proposed by the same analyst (Claude, working for the author) who designed, runs and reports this experiment. There is no independent analyst. The safeguards below are meant to make the outcome independent of that analyst's preferences.

1. **Code identity verified.**
   - The scoring process (PID in `research/logs/E010.pid`) started at 13:39:10 +0545, 3 s after the tagged commit (13:39:07).
   - `git diff protocol-E007 -- pbu/ research/protocols/ research/e010/` was empty during the run.
2. **No peeking.**
   - Partial outputs (`research/results/e010/part_*.parquet`) will not be read, summarised or analysed before the run completes.
   - Progress is monitored only through line counts in `research/logs/E010_run.log`.
3. **Output sealed before analysis.** On completion, the SHA-256 of `e010_mace.parquet` and the run log are committed *before* the analysis command is executed.
4. **Single analysis run.**
   - The frozen analysis command is executed once, after re-checking that `git diff protocol-E007 -- pbu/e010_confirm.py` is empty.
   - Its JSON and log are committed immediately and unedited.
5. **Mechanical verdicts.**
   - The reports quote each primary verdict exactly as produced by the frozen code (`primary.*.verdict`).
   - Interpretation follows protocol §10 word for word. Verdicts are not re-worded to soften an unfavourable outcome.
6. **Independent re-computation.**
   - After the frozen analysis, the five primary point estimates (Δ_N, Δ_L, Δ_L − Δ_N, G_N, G_L) and trends are recomputed by a separately written script that shares no analysis helpers with `pbu/e010_confirm.py`.
   - Agreement or disagreement is reported. If they disagree, the frozen result stays the primary record, the discrepancy is reported, and the cause is investigated as a deviation.
7. **Bugs found after outcome access.** The original output is preserved and reported. Any fix is listed here, with original and corrected results side by side. A fix that changes a verdict is reported as such, together with an assessment of whether the fix itself could have been outcome-motivated.
8. **No added analyses in the protocol's sections.**
   - No additional strata, labels, thresholds, pressure ranges or score variants will be added to the primary or secondary results.
   - Anything else is labelled *post-hoc exploratory*, kept in a separate section and not used for any verdict.
9. **Crash handling.**
   - If the run stops, it is resumed from checkpoints with the same code, as allowed by protocol §9.
   - Every restart is logged here.
10. **Unfavourable outcomes stated plainly.** The claim assessment states whether C2 (the analyst's own finding) is supported, weakened, rejected or unresolved, with the same prominence in each case.

## Reporting commitments (requested by the author during the run, before any outcome was accessed)

These add reporting requirements. They do not change any test, threshold or decision rule.

11. **Effect sizes first.**
    - Every primary and secondary result is reported as an effect size (Δ, G, B values, differences) with its 95% interval, as well as the decision bound and one-sided bootstrap proportion.
    - A "significant" verdict is not described as important unless the effect size warrants it. For reference, rank-correlation differences below about 0.05 are described as small.
    - Neither "significant" nor "not significant" is used without the effect size beside it.
12. **Group-specific sample sizes and precision.**
    - For each stratum (N, L, A), report the number of structures, materials and chemical systems; per-pressure cell counts; and interval widths.
    - Differences in precision between strata are stated explicitly whenever strata are compared, including for H3.
13. **Reference-specific interpretation.**
    - Each finding is classified as one of: (a) model-uncertainty behaviour, i.e. how u ranks errors against a given reference; (b) DFT-reference disagreement, i.e. how the two references' labels differ (S6, E005 agreement); or (c) not separable with these data.
    - In particular, a lanthanide-specific pattern is not attributed to model uncertainty when S6 shows the references disagree for lanthanides.
14. **All five primary decisions in every summary.**
    - H1-N, H1-L, H3, H2-N and H2-L appear together, in that fixed order, with their effect sizes, in every summary table: `E007_RESULTS.md`, `E007_CLAIM_ASSESSMENT.md`, and any later manuscript text.
    - No subset is reported alone.
15. **Raw outputs preserved independently of the analysis scripts.**
    - On completion, and before the analysis runs, `research/results/e010/e010_mace.parquet`, all `part_*.parquet` checkpoints and `research/logs/E010_run.log` are copied to `research/archive/E010_raw/`.
    - The archive gets a SHA-256 manifest, is set read-only (`chmod a-w`) and is committed.
    - Analysis scripts read from the working copy; the archive is never written again. Any later analysis can be checked against the archived checksums.

## Execution outcome log (2026-12-17, after completion)

| # | Item | Deviation? | Detail |
|---|---|---|---|
| E1 | Run | None | Single uninterrupted run, no restarts. 19,239 / 19,239 structures, 0 failures. Code identical to tag. |
| E2 | Peeking | None | Partial outputs were not read. Monitoring used only the progress lines of `E010_run.log`. |
| E3 | Sealing | None | Raw outputs archived read-only with SHA-256 and committed (e661ad1) before the analysis command ran. |
| E4 | Analysis | None | The frozen command ran once; output committed unedited (0fc2990). The tool moved the foreground command to the background after 600 s; the process itself was not interrupted or re-run. |
| E5 | Independent check | None | The separately written script reproduces all five primary statistics and both trends (agreement ≥ 4 decimals). |
| E6 | Cell sizes / failure rate | None | No cell below 300; failure rate 0%, below the 1% flag. |
| E7 | Non-finite scores | As pre-specified | 341 structures with u = +∞ were retained and ranked highest (§3). No NaN. |
| E8 | Reporting | Note | The protocol's §10 rules cover the observed pattern: H1-N rise, H3 inconclusive. They are applied verbatim in the claim assessment. H2-L "u better" is reported with its reference confound (commitment 13). This is interpretation, not a change to any test. |

**No protocol deviations occurred.**
