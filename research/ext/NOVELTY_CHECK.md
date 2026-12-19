# Novelty check (2026-12-18; evidence for gate criterion 1)

Method: three web searches and a reading of three recent preprints by an AI agent. None was read completely (parts of appendices or supplements unread). This is **not** a systematic review.

| Paper | Overlap | Does not cover |
|---|---|---|
| Sevi & Laulainen, arXiv:2611.30066 (Nov 2026) | MACE-MP, CHGNet and ORB-v3. Latent novelty detects shift but ranks error severity weakly (\|ρ\| < 0.35). Decision-level DFT savings at fixed recall, mostly null or negative | Pressure; strain or composition baselines; incremental value; second DFT reference |
| Mehdi, Cho & Isayev, arXiv:2605.00640 (May 2026) | Reliability classifier on frozen embeddings; best at flagging severe outliers | Periodic solids; pressure; forces; physical baselines |
| De Breuck et al., arXiv:2610.14891 (Oct 2026) | WBM-MatPES pressure benchmark (our second reference; v9 ref. [2]) | Any uncertainty signal |

## What this does to the claims
- **No longer claimable as new in general:** "latent distance ranks error size weakly" and "better diagnostics do not automatically save DFT". 2611.30066 reports both for near-ambient discovery. Our results support them under compression.
- **No prior report found:** uncertainty tested for *incremental* value over compression strain; a model-only strain signal; the effect of reference offsets on uncertainty *trends*; force versus energy informativeness of one confidence head under pressure.
- 2611.30066 and 2605.00640 must be cited and discussed. v9 cites neither.

## Open (updated after a second reading the same day)
- EPIC (arXiv:2611.00942, v9 ref. [5]) does scan compression (0.85–1.15 V0), and finds its uncertainty minimum is often displaced towards compressed volumes. It compares only with other uncertainty methods; no strain baseline was found (part of the text was read only as an automated summary).
- arXiv:2605.00640 reports that its post-hoc classifier beats ensemble disagreement. Our ensemble result must be discussed against it. Abstract only was read in this pass.
- A UQ benchmark for neural-network potentials, seen as a title, is still unread.
- Provisional status for criterion 1: no disqualifying prior work found; contribution is incremental and evaluative.

## Journal notes (criterion 7, provisional)
- Machine Learning: Science and Technology: a data availability statement is mandatory and is checked before publication; fully open access and funded by article charges.
- Charge: sources conflict (IOP page £1,900 / €2,255 / $2,680 excluding VAT; another guide about £2,680). Confirm on the IOP page, including country reductions.
- Scope (author guidelines page, read 2026-12-18): papers should "make conceptual or methodological advances in machine learning with applications to (or motivated by) scientific problems" or "advance the state of the art of machine learning-driven applications in the sciences". The page also warns that "Reporting incremental steps forward from previous work is usually not sufficient."
- Metrics page: acceptance rate 20%, **desk rejection 73%**, median 112 days to acceptance, impact factor 4.2.
- Article types, length limits and an AI-use policy were not found on the pages that loaded; the "about" page returned 404. Check by hand.
