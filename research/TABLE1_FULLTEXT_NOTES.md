# Table 1: full-text record (v9)
Source: full arXiv HTML text of refs [4], [17], [7] and [18], read 2026-12-17. The first ~80k characters per paper were read verbatim; the remainder was partly summarised.

| Ref | Methods | Shift studied | Within-condition ranking | Non-UQ baselines | More than one DFT reference | Calibration under the shift | Pressure |
|---|---|---|---|---|---|---|---|
| [4] Kurniawan et al. 2508.06456 | bootstrap, MC dropout, random init, snapshot ensembles (§2.3) | carbon allotropes, lattice strain ±10–20% (§4.3) | per structure type, in-distribution only (§3.1) | none | single PBE (§2.2) | qualitative: "most of the DFT reference values fall outside the predicted uncertainty bounds" (§3.2) | compression only as negative strain |
| [17] Hu et al. 2208.08337 | ensembles, MC dropout, NLL + distances, CP + latent distance | QM9 without fluorine (F−) → F+ (§3.4) | pooled | none | one level per dataset | yes: 26% coverage vs 90% expected for F+ (§3.4) | no |
| [7] Ho, Ortner, Wang 2510.00721 | LLPR, CP, class-based CP, flexible calibration | dopants (III.2), MD trajectory (III.3), PBE → PBEsol / ωB97M-V (III.4) | per element (Fig. 4) | random selection | yes (III.4) | yes for OMol25 (Fig. 9) | no |
| [18] Liu et al. 2507.21297 | heterogeneous uMLIP ensemble U(1) | external datasets, W dimers, MoNbTaW, tensile strain | per dataset category (Fig. 3a) | ORB confidence (Fig. 2d–f) | external sets (Table S2) | accuracy–retention curves only | no (tension only) |
