# Amendment 1 to protocol V11

Written while E025 was being scored, before any V11 analysis was run and before any label was compared with a model output. The eight decisions and the frozen code do not change.

1. **Overlap.** 233 of the 6,500 OMat24 chemical systems (all roles) also occur in E014 and 284 in E019, the data on which the guards were fitted. The structures and labels differ (other generator, other DFT code). A sensitivity analysis repeats G2, G4, G6, G7 and G8 without these systems. It cannot change a verdict; a different sign or a lost acceptance criterion will be reported next to the main result.
2. **Parent crystals.** OMat24 structures start from Alexandria PBE crystals. E024 is called a second dataset and not an independent source of structures.
3. **Independent check.** `audit/check_v11.py` was committed before any V11 analysis. On E019 data its signals agree with the project code exactly. Learned-guard scores differed for 31 of 5,000 structures because of rounding of log(0) floors; the check now uses the same rounding.
