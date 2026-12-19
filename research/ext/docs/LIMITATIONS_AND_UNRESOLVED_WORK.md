# Limitations and unresolved work

| # | Open item | Why it matters | Status | Realistic next step |
|---|---|---|---|---|
| 1 | Missing-element flag + ensemble rule is post hoc | It is the only constructive result | Unresolved | Freeze the rule and test it on a third dataset |
| 2 | All externally tested models were trained on MPtrj | No claim about uMLIPs in general | Unresolved | Run ORB-v3 and MatterSim on the 5,000 OpenCSP structures: one Kaggle GPU session started by the author |
| 3 | Cause of strain's failure not isolated | Datasets differ in several ways at once | Partially resolved | See `DISTRIBUTION_SHIFT_REPORT.md`; needs DFT |
| 4 | Per-structure predictions not public | Nobody can regenerate the tables | Unresolved | Zenodo deposit (about 1 GB), by the author |
| 5 | No human expert has read the paper | Errors of physical interpretation may remain | Unresolved | One high-pressure or uMLIP researcher |
| 6 | Lanthanide reference error | Both references are PBE | **Impossible here** | DFT+U or hybrid calculations on 30–50 compounds; HPC |
| 7 | No DFT timings | Savings cannot be given in CPU hours | Impossible here | Timings from a new DFT run |
| 8 | Ensemble of unmatched members | May not represent deep ensembles | Unresolved | Train five seeds of one small model on MPtrj; GPU |
| 9 | Relaxation failure, phase transitions, phonons | Main practical uses at high pressure | Not studied | Separate study |
| 10 | V6 and pre-specified budget curves flawed by ties | One decision lost | Disclosed, repaired post hoc | Specify tie-breaking in the next protocol |
| 11 | OpenCSP count (1,195,867 against 1,522,206 stated) | Possible unknown filter in the archive | Largely explained: the difference, 326,339, equals exactly the size the OpenCSP paper gives for its subset of MD structures started from MPtrj crystals (section V.1), and no folder in the archive is labelled as MD. The paper does not state that this subset was left out, so this is an inference. Recount from array headers: 953,721 + 118,796 + 123,350 = 1,195,867 | Ask the dataset authors |
| 12 | Clean-environment rerun not done | Reproducibility unproven | Unresolved | Run on a second machine |
| 13 | Literature search targeted, not systematic | Prior work may be missing | Partially resolved | Read the remaining UQ benchmark paper; citation search |
| 14 | Trained reliability classifiers (arXiv:2605.00640) not compared | A strong competitor is missing | Unresolved | CPU-feasible; needs a separate protocol |
