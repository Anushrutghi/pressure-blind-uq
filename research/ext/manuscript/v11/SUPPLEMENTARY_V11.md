---
title: "Supplementary Information: Disagreement Between Architectures Warns of Failure in Universal Interatomic Potentials Under Compression: Prospective Tests on Two External Datasets"
authors: "Anushrut Ghimire"
affiliation: "Independent researcher"
date: "December 2026 · accompanies version 11"
keywords: "supplementary tables · protocols · negative results"
---

::: abstract
Part A gives the full results and the protocols of the prospective experiments of version 11. Part B gives the full results of experiments E013–E018 and refers to version 10 of the preprint. Part C reproduces the Supplementary Information of version 9. Section numbers and cross-references inside Parts B and C refer to those versions. Claims there that differ from version 11 are superseded by it.
:::

# Part A. Prospective experiments of version 11

## A1. Warning rule on new systems (E019)


**Table A1.** Pre-registered decisions of E019.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| R1 | 0.101 | [0.072, 0.128] | [0.062, 0.138] | 2500 | supported |
| R2 | 0.062 | [0.023, 0.100] | [0.011, 0.111] | 2500 | supported |
| R3 | 0.115 | [0.084, 0.148] | [0.074, 0.162] | 4328 | supported |
| R4 | 0.403 | [0.351, 0.504] | [0.329, 0.529] | 5000 | supported |
| R5 | 0.477 | [0.426, 0.524] | [0.413, 0.538] | 2500 | supported |


## A2. Matched chemical systems (E021)


**Table A2.** Decisions; 1439 pairs, 1046 chemical systems.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| M1 | 0.241 | [0.176, 0.306] | [0.164, 0.312] | 1439 | supported |
| M2 | 0.021 | [−0.049, 0.094] | [−0.062, 0.103] | 1439 | inconclusive |


**Table A3.** Sensitivity of E021. Differences Alexandria − OpenCSP.

| Comparison | Estimate | 95% interval |
|---|---|---|
| M1 offsets removed | +0.05 | [−0.02, 0.13] |
| M2 offsets removed | −0.09 | [−0.16, −0.02] |
| ensemble | +0.09 | [0.03, 0.16] |
| ensemble offsets removed | −0.04 | [−0.11, 0.03] |

Errors of matched pairs agree weakly in rank (0.24), and model strain agrees well (0.77).

## A3. Calibration under shift (E022, exploratory)


**Table A4.** Nominal 90% intervals, Alexandria → Alexandria.

| Grouping and scale | Coverage [95%] | Worst subgroup | Median half-width (eV/atom) | Median interval score |
|---|---|---|---|---|
| global, constant | 0.899 [0.893, 0.906] | 0.55 | 0.98 | 1.96 |
| global, u | 0.898 [0.892, 0.905] | 0.81 | 0.45 | 0.92 |
| pressure, constant | 0.902 [0.895, 0.910] | 0.84 | 0.55 | 1.11 |
| pressure, u | 0.897 [0.891, 0.904] | 0.86 | 0.39 | 0.98 |
| chemistry, constant | 0.899 [0.894, 0.905] | 0.66 | 1.39 | 2.78 |
| chemistry, u | 0.899 [0.893, 0.905] | 0.79 | 0.43 | 0.97 |
| pressure x chemistry, constant | 0.901 [0.894, 0.909] | 0.89 | 0.64 | 1.28 |
| pressure x chemistry, u | 0.898 [0.892, 0.904] | 0.88 | 0.40 | 1.00 |


**Table A5.** Nominal 90% intervals, Alexandria → OpenCSP.

| Grouping and scale | Coverage [95%] | Worst subgroup | Median half-width (eV/atom) | Median interval score |
|---|---|---|---|---|
| global, constant | 0.741 [0.730, 0.753] | 0.60 | 0.41 | 0.82 |
| global, u | 0.823 [0.813, 0.834] | 0.77 | 0.48 | 1.21 |
| pressure, constant | 0.565 [0.551, 0.577] | 0.27 | 0.24 | 1.54 |
| pressure, u | 0.809 [0.798, 0.820] | 0.67 | 0.49 | 1.32 |
| chemistry, constant | 0.699 [0.686, 0.712] | 0.50 | 0.30 | 1.08 |
| chemistry, u | 0.827 [0.818, 0.837] | 0.75 | 0.50 | 1.27 |
| pressure x chemistry, constant | 0.543 [0.529, 0.557] | 0.22 | 0.21 | 1.28 |
| pressure x chemistry, u | 0.815 [0.805, 0.826] | 0.63 | 0.50 | 1.38 |


**Table A6.** Nominal 90% intervals, OpenCSP → new OpenCSP systems.

| Grouping and scale | Coverage [95%] | Worst subgroup | Median half-width (eV/atom) | Median interval score |
|---|---|---|---|---|
| global, constant | 0.931 [0.924, 0.937] | 0.84 | 1.19 | 2.38 |
| global, u | 0.912 [0.904, 0.920] | 0.84 | 0.68 | 1.37 |
| global, ens | 0.939 [0.933, 0.945] | 0.89 | 1.03 | 2.06 |
| pressure, constant | 0.923 [0.916, 0.929] | 0.89 | 1.07 | 2.13 |
| pressure, u | 0.913 [0.904, 0.920] | 0.89 | 0.79 | 1.70 |
| pressure, ens | 0.929 [0.923, 0.935] | 0.89 | 0.98 | 2.28 |
| chemistry, constant | 0.932 [0.925, 0.940] | 0.85 | 1.22 | 2.45 |
| chemistry, u | 0.909 [0.901, 0.917] | 0.82 | 0.72 | 1.46 |
| chemistry, ens | 0.941 [0.935, 0.947] | 0.90 | 1.06 | 2.13 |
| pressure x chemistry, constant | 0.923 [0.916, 0.929] | 0.89 | 1.02 | 2.04 |
| pressure x chemistry, u | 0.909 [0.900, 0.917] | 0.88 | 0.76 | 1.65 |
| pressure x chemistry, ens | 0.924 [0.918, 0.931] | 0.86 | 1.02 | 2.26 |
| missing element, constant | 0.916 [0.909, 0.923] | 0.82 | 0.82 | 1.64 |
| missing element, u | 0.916 [0.909, 0.923] | 0.84 | 0.73 | 1.46 |
| missing element, ens | 0.914 [0.907, 0.922] | 0.86 | 0.68 | 1.53 |


**Table A7.** Local recalibration on OpenCSP; 100 random draws of the calibration sample.

| Labels | Width | Mean coverage | 5th percentile of coverage | Median half-width (eV/atom) |
|---|---|---|---|---|
| 50 | constant | 0.905 | 0.833 | 0.98 |
| 50 | ensemble spread | 0.907 | 0.839 | 0.81 |
| 100 | constant | 0.902 | 0.846 | 0.98 |
| 100 | ensemble spread | 0.902 | 0.848 | 0.77 |
| 200 | constant | 0.904 | 0.875 | 0.96 |
| 200 | ensemble spread | 0.904 | 0.871 | 0.77 |
| 500 | constant | 0.899 | 0.879 | 0.93 |
| 500 | ensemble spread | 0.900 | 0.876 | 0.74 |
| 1000 | constant | 0.900 | 0.883 | 0.94 |
| 1000 | ensemble spread | 0.901 | 0.883 | 0.74 |


## A4. PRESSURE-GUARD on OpenCSP (E025)


**Table A8.** Decisions. Structures without a usable offset, dropped: 0.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| G1 | 0.212 | [0.160, 0.261] | [0.136, 0.280] | 3000 | supported |
| G3 | 0.108 | [0.042, 0.184] | [0.014, 0.217] | 3000 | supported |
| G5 | – | – | – | – | no structure accepted |


**Table A9.** Within-bin correlation with the energy error.

| Signal | All | No missing element | Least-squares offsets, all |
|---|---|---|---|
| latent distance, max | 0.37 | 0.18 | 0.35 |
| latent distance, mean | 0.03 | 0.22 | 0.04 |
| ensemble spread | 0.25 | 0.34 | 0.25 |
| force disagreement, largest atom | 0.04 | 0.17 | 0.04 |
| force disagreement, mean | 0.01 | 0.18 | 0.01 |
| pressure spread | 0.06 | 0.25 | 0.07 |
| model force | 0.07 | 0.13 | 0.06 |
| model pressure | −0.19 | 0.08 | −0.18 |
| simple guard | 0.46 | 0.34 | 0.44 |
| learned guard | 0.49 | 0.35 | 0.47 |


**Table A10.** Detection of errors above 0.5 eV/atom (772 events).

| Signal | AUROC | AUPRC | Recall at 1% | 5% | 10% | 20% | 50% | Precision at 10% | False-alarm rate at 10% |
|---|---|---|---|---|---|---|---|---|---|
| latent distance, max | 0.74 | 0.48 | 0.02 | 0.11 | 0.22 | 0.43 | 0.76 | 0.55 | 0.06 |
| latent distance, mean | 0.59 | 0.36 | 0.03 | 0.09 | 0.18 | 0.30 | 0.57 | 0.46 | 0.07 |
| ensemble spread | 0.68 | 0.43 | 0.02 | 0.10 | 0.21 | 0.38 | 0.70 | 0.54 | 0.06 |
| force disagreement, largest atom | 0.56 | 0.35 | 0.02 | 0.10 | 0.18 | 0.30 | 0.57 | 0.46 | 0.07 |
| force disagreement, mean | 0.54 | 0.34 | 0.02 | 0.11 | 0.19 | 0.29 | 0.54 | 0.48 | 0.07 |
| pressure spread | 0.62 | 0.37 | 0.02 | 0.10 | 0.18 | 0.31 | 0.63 | 0.45 | 0.07 |
| model force | 0.57 | 0.37 | 0.03 | 0.11 | 0.19 | 0.29 | 0.58 | 0.48 | 0.07 |
| model pressure | 0.51 | 0.36 | 0.03 | 0.14 | 0.19 | 0.26 | 0.47 | 0.49 | 0.07 |
| simple guard | 0.79 | 0.54 | 0.02 | 0.12 | 0.24 | 0.44 | 0.83 | 0.61 | 0.05 |
| learned guard | 0.81 | 0.63 | 0.03 | 0.16 | 0.29 | 0.49 | 0.84 | 0.75 | 0.03 |
| random | 0.49 | 0.26 | 0.01 | 0.05 | 0.10 | 0.19 | 0.49 | 0.25 | 0.10 |


**Table A11.** Detection of errors above 1 eV/atom (353 events).

| Signal | AUROC | AUPRC | Recall at 1% | 5% | 10% | 20% | 50% | Precision at 10% | False-alarm rate at 10% |
|---|---|---|---|---|---|---|---|---|---|
| latent distance, max | 0.74 | 0.27 | 0.03 | 0.13 | 0.26 | 0.52 | 0.80 | 0.31 | 0.08 |
| latent distance, mean | 0.52 | 0.18 | 0.05 | 0.13 | 0.17 | 0.27 | 0.49 | 0.20 | 0.09 |
| ensemble spread | 0.66 | 0.23 | 0.03 | 0.14 | 0.24 | 0.42 | 0.70 | 0.28 | 0.08 |
| force disagreement, largest atom | 0.51 | 0.17 | 0.03 | 0.14 | 0.20 | 0.29 | 0.50 | 0.23 | 0.09 |
| force disagreement, mean | 0.49 | 0.17 | 0.04 | 0.13 | 0.20 | 0.28 | 0.47 | 0.23 | 0.09 |
| pressure spread | 0.59 | 0.19 | 0.03 | 0.15 | 0.21 | 0.30 | 0.61 | 0.24 | 0.09 |
| model force | 0.51 | 0.20 | 0.05 | 0.14 | 0.20 | 0.28 | 0.51 | 0.23 | 0.09 |
| model pressure | 0.43 | 0.22 | 0.07 | 0.17 | 0.18 | 0.20 | 0.35 | 0.22 | 0.09 |
| simple guard | 0.81 | 0.32 | 0.03 | 0.16 | 0.29 | 0.53 | 0.90 | 0.34 | 0.08 |
| learned guard | 0.87 | 0.52 | 0.07 | 0.29 | 0.45 | 0.68 | 0.94 | 0.53 | 0.05 |
| random | 0.47 | 0.11 | 0.01 | 0.05 | 0.08 | 0.20 | 0.46 | 0.10 | 0.10 |


**Table A12.** Acceptance tier, calibrated with the original procedure.

| Score | Accepted | Large errors among accepted | Upper 95% bound | Severe errors accepted / all |
|---|---|---|---|---|
| learned guard | 0.00 | – | – | 0 / 353 |
| simple guard | 0.38 | 0.068 | 0.081 | 20 / 353 |
| ensemble spread | 0.00 | – | – | 0 / 353 |
| latent distance, max | 0.00 | – | – | 0 / 353 |
| model pressure | 0.00 | – | – | 0 / 353 |


## A5. PRESSURE-GUARD on OMat24 (E024)


**Table A13.** Decisions. Structures without a usable offset, dropped: 83.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| G2 | −0.020 | [−0.079, 0.044] | [−0.104, 0.065] | 3924 | inconclusive |
| G4 | 0.060 | [0.023, 0.096] | [0.007, 0.109] | 3924 | supported |
| G7 | 0.204 | [0.167, 0.241] | [0.151, 0.256] | 3852 | supported |
| G8 | −0.296 | [−0.335, −0.256] | [−0.352, −0.238] | 3924 | contradicted |
| G6 | 0.024 | – | ≤ 0.031 | – | supported |


**Table A14.** Within-bin correlation with the energy error.

| Signal | All | No missing element | Least-squares offsets, all |
|---|---|---|---|
| latent distance, max | 0.14 | 0.13 | 0.14 |
| latent distance, mean | 0.15 | 0.15 | 0.16 |
| ensemble spread | 0.33 | 0.33 | 0.32 |
| force disagreement, largest atom | 0.25 | 0.25 | 0.25 |
| force disagreement, mean | 0.28 | 0.28 | 0.28 |
| pressure spread | 0.25 | 0.24 | 0.25 |
| model force | −0.03 | −0.02 | −0.02 |
| model pressure | −0.15 | −0.15 | −0.15 |
| simple guard | 0.33 | 0.33 | 0.32 |
| learned guard | 0.28 | 0.28 | 0.28 |
| model strain | −0.16 | −0.15 | −0.16 |


**Table A15.** Detection of errors above 0.5 eV/atom (96 events).

| Signal | AUROC | AUPRC | Recall at 1% | 5% | 10% | 20% | 50% | Precision at 10% | False-alarm rate at 10% |
|---|---|---|---|---|---|---|---|---|---|
| latent distance, max | 0.69 | 0.06 | 0.03 | 0.18 | 0.28 | 0.43 | 0.75 | 0.07 | 0.10 |
| latent distance, mean | 0.71 | 0.14 | 0.09 | 0.25 | 0.34 | 0.50 | 0.76 | 0.08 | 0.09 |
| ensemble spread | 0.75 | 0.17 | 0.11 | 0.31 | 0.45 | 0.58 | 0.78 | 0.11 | 0.09 |
| force disagreement, largest atom | 0.70 | 0.13 | 0.08 | 0.24 | 0.34 | 0.49 | 0.72 | 0.08 | 0.09 |
| force disagreement, mean | 0.72 | 0.15 | 0.11 | 0.25 | 0.34 | 0.54 | 0.78 | 0.08 | 0.09 |
| pressure spread | 0.68 | 0.11 | 0.08 | 0.17 | 0.31 | 0.50 | 0.70 | 0.08 | 0.09 |
| model force | 0.54 | 0.09 | 0.07 | 0.11 | 0.16 | 0.30 | 0.51 | 0.04 | 0.10 |
| model pressure | 0.54 | 0.08 | 0.06 | 0.09 | 0.12 | 0.28 | 0.57 | 0.03 | 0.10 |
| simple guard | 0.75 | 0.14 | 0.09 | 0.27 | 0.46 | 0.60 | 0.78 | 0.11 | 0.09 |
| learned guard | 0.74 | 0.14 | 0.09 | 0.27 | 0.40 | 0.62 | 0.78 | 0.10 | 0.09 |
| model strain | 0.49 | 0.07 | 0.06 | 0.09 | 0.11 | 0.24 | 0.46 | 0.03 | 0.10 |
| random | 0.52 | 0.03 | 0.00 | 0.06 | 0.10 | 0.29 | 0.52 | 0.03 | 0.10 |


**Table A16.** Detection of errors above 0.382 eV/atom (197 events).

| Signal | AUROC | AUPRC | Recall at 1% | 5% | 10% | 20% | 50% | Precision at 10% | False-alarm rate at 10% |
|---|---|---|---|---|---|---|---|---|---|
| latent distance, max | 0.68 | 0.10 | 0.03 | 0.15 | 0.24 | 0.41 | 0.77 | 0.12 | 0.09 |
| latent distance, mean | 0.70 | 0.16 | 0.06 | 0.20 | 0.29 | 0.48 | 0.76 | 0.15 | 0.09 |
| ensemble spread | 0.76 | 0.21 | 0.08 | 0.26 | 0.41 | 0.59 | 0.79 | 0.20 | 0.08 |
| force disagreement, largest atom | 0.72 | 0.17 | 0.06 | 0.21 | 0.34 | 0.51 | 0.76 | 0.17 | 0.09 |
| force disagreement, mean | 0.74 | 0.19 | 0.08 | 0.24 | 0.38 | 0.55 | 0.79 | 0.19 | 0.09 |
| pressure spread | 0.69 | 0.16 | 0.08 | 0.18 | 0.32 | 0.48 | 0.72 | 0.16 | 0.09 |
| model force | 0.58 | 0.10 | 0.04 | 0.10 | 0.16 | 0.32 | 0.58 | 0.08 | 0.10 |
| model pressure | 0.57 | 0.10 | 0.05 | 0.10 | 0.16 | 0.30 | 0.61 | 0.08 | 0.10 |
| simple guard | 0.76 | 0.20 | 0.07 | 0.23 | 0.40 | 0.59 | 0.79 | 0.20 | 0.08 |
| learned guard | 0.74 | 0.18 | 0.06 | 0.22 | 0.39 | 0.59 | 0.77 | 0.19 | 0.08 |
| model strain | 0.52 | 0.09 | 0.05 | 0.10 | 0.16 | 0.25 | 0.52 | 0.08 | 0.10 |
| random | 0.51 | 0.05 | 0.01 | 0.07 | 0.11 | 0.23 | 0.50 | 0.05 | 0.10 |


**Table A17.** Acceptance tier, calibrated with the original procedure.

| Score | Accepted | Large errors among accepted | Upper 95% bound | Severe errors accepted / all |
|---|---|---|---|---|
| learned guard | 1.00 | 0.024 | 0.029 | 196 / 197 |
| simple guard | 1.00 | 0.023 | 0.028 | 192 / 197 |
| ensemble spread | 1.00 | 0.023 | 0.028 | 193 / 197 |
| latent distance, max | 0.00 | – | – | 0 / 197 |
| model pressure | 0.00 | – | – | 0 / 197 |


**Table A18.** E024 without chemical systems that occur in the development data (n = 3597).

| ID | Main | Without overlap |
|---|---|---|
| G2 | −0.020 | −0.011 |
| G4 | 0.060 | 0.059 |
| G6 | 0.024 | 0.024 |
| G7 | 0.204 | 0.208 |
| G8 | −0.296 | −0.290 |


## A6. Change of training data (E026)


**Table A19.** Decisions.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| T1 | 0.146 | [0.096, 0.196] | [0.086, 0.206] | 1682 | supported |
| T2 | −0.051 | [−0.092, −0.012] | [−0.101, −0.003] | 2500 | supported |
| T3 | 0.565 | [0.523, 0.605] | [0.516, 0.614] | 2500 | supported |


**Table A20.** Within-bin correlations.

| Signal | Error judged | All | No element missing from MPtrj reference |
|---|---|---|---|
| latent distance, own reference | OMat24-trained | 0.48 | 0.27 |
| model strain | OMat24-trained | −0.05 | 0.08 |
| ensemble spread | OMat24-trained | 0.12 | 0.18 |
| disagreement with the other model | OMat24-trained | 0.45 | 0.27 |
| latent distance, MPtrj reference | MPtrj-trained | 0.35 | 0.12 |
| model strain | MPtrj-trained | −0.07 | 0.09 |
| ensemble spread | MPtrj-trained | 0.21 | 0.31 |
| disagreement with the other model | MPtrj-trained | 0.78 | 0.72 |


## A7. Cross-model disagreement (E027)


**Table A21.** Decisions of Amendment 2.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| H1 | 0.321 | [0.290, 0.352] | [0.278, 0.365] | 4999 | supported |
| H2 | 0.323 | [0.282, 0.361] | [0.265, 0.377] | 3000 | supported |
| H4 | 0.278 | [0.222, 0.334] | [0.197, 0.360] | 3000 | supported |
| H6 | 0.144 | [0.099, 0.192] | [0.084, 0.211] | 3000 | supported |
| H8 | 0.083 | – | ≤ 0.099 | – | supported |
| H3 | 0.038 | [0.002, 0.073] | [−0.011, 0.086] | 3924 | inconclusive |
| H5 | 0.117 | [0.046, 0.190] | [0.020, 0.222] | 3924 | supported |
| H7 | 0.102 | [0.038, 0.171] | [0.011, 0.199] | 3924 | supported |
| H9 | 0.023 | – | ≤ 0.030 | – | supported |


**Table A22.** OpenCSP: errors above 1.00 eV/atom (353 events); structures without a CHGNet result: 0.

| Signal | Correlation, all | No missing element | AUROC | AUPRC | Recall at 5% | 10% | 20% |
|---|---|---|---|---|---|---|---|
| disagreement MACE–CHGNet | 0.58 | 0.56 | 0.91 | 0.57 | 0.28 | 0.52 | 0.80 |
| ensemble spread | 0.25 | 0.34 | 0.66 | 0.23 | 0.14 | 0.24 | 0.42 |
| latent distance, max | 0.37 | 0.18 | 0.74 | 0.27 | 0.13 | 0.24 | 0.53 |
| learned guard | 0.49 | 0.35 | 0.87 | 0.52 | 0.29 | 0.45 | 0.68 |
| cross-model guard | 0.62 | 0.52 | 0.95 | 0.76 | 0.38 | 0.59 | 0.84 |


**Table A23.** OMat24: errors above 0.38 eV/atom (197 events); structures without a CHGNet result: 0.

| Signal | Correlation, all | No missing element | AUROC | AUPRC | Recall at 5% | 10% | 20% |
|---|---|---|---|---|---|---|---|
| disagreement MACE–CHGNet | 0.37 | 0.37 | 0.78 | 0.31 | 0.38 | 0.52 | 0.64 |
| ensemble spread | 0.33 | 0.33 | 0.76 | 0.21 | 0.26 | 0.41 | 0.59 |
| latent distance, max | 0.14 | 0.13 | 0.68 | 0.10 | 0.15 | 0.24 | 0.41 |
| learned guard | 0.28 | 0.28 | 0.74 | 0.18 | 0.22 | 0.39 | 0.59 |
| cross-model guard | 0.21 | 0.20 | 0.77 | 0.27 | 0.31 | 0.49 | 0.59 |


## A8. Corrected acceptance step (E028)


**Table A24.** Decisions of Amendment 3; 1000 calibration and 3000 test structures; base rate of large errors 0.254.

| ID | Estimate | 95% interval | Adjusted interval or bound | n | Verdict |
|---|---|---|---|---|---|
| K1 | 0.048 | – | ≤ 0.061 | – | supported |
| K2 | 0.606 | – | ≥ 0.585 | – | supported |
| K3 | 0.364 | [0.311, 0.422] | [0.295, 0.441] | 3000 | supported |
| K4 | 0.355 | [0.312, 0.396] | [0.300, 0.407] | 3000 | supported |


**Table A25.** Acceptance with the corrected procedure. Only the first row was pre-registered as a decision.

| Score | Accepted | Large errors among accepted | Upper adjusted bound | Severe errors accepted / all | Median error (eV/atom) |
|---|---|---|---|---|---|
| cross-model guard | 0.61 | 0.048 | 0.061 | 3 / 349 | 0.13 |
| learned guard | 0.32 | 0.050 | 0.068 | 14 / 349 | 0.11 |
| simple guard | 0.23 | 0.057 | 0.081 | 11 / 349 | 0.11 |
| disagreement MACE–CHGNet | 0.00 | – | – | 0 / 349 | – |
| ensemble spread | 0.00 | – | – | 0 / 349 | – |
| latent distance, max | 0.00 | – | – | 0 / 349 | – |


**Table A26.** Pre-registered score: large errors among accepted structures, by group (secondary).

| Group | Large errors | Accepted | Rate |
|---|---|---|---|
| 0–20 GPa | 10 | 445 | 0.022 |
| 20–40 GPa | 9 | 328 | 0.027 |
| 40–60 GPa | 21 | 331 | 0.063 |
| 60–80 GPa | 18 | 377 | 0.048 |
| 80–100 GPa | 30 | 336 | 0.089 |
| 2 elements | 0 | 1 | 0.000 |
| 3 elements | 86 | 1736 | 0.050 |
| 4 elements | 2 | 80 | 0.025 |
| no missing element | 81 | 1761 | 0.046 |
| missing element | 7 | 56 | 0.125 |


**Table A27.** Signals on the E028 test set.

| Signal | Correlation, all | No missing element | Recall at 5% | 10% | 20% |
|---|---|---|---|---|---|
| cross-model guard | 0.61 | 0.49 | 0.37 | 0.62 | 0.88 |
| learned guard | 0.47 | 0.33 | 0.31 | 0.47 | 0.69 |
| simple guard | 0.44 | 0.31 | 0.17 | 0.33 | 0.57 |
| disagreement MACE–CHGNet | 0.57 | 0.52 | 0.26 | 0.54 | 0.82 |
| ensemble spread | 0.22 | 0.31 | 0.15 | 0.26 | 0.40 |
| latent distance, max | 0.37 | 0.18 | 0.14 | 0.27 | 0.56 |
| model pressure | −0.22 | 0.05 | 0.18 | 0.20 | 0.21 |


## A9. Independent recomputation


**Table A28.** Point estimates from the project code and from scripts that import none of it. Agreement means a difference below 0.01.

| ID | Project code | Independent script | Agree |
|---|---|---|---|
| M1 | 0.2408 | 0.2408 | yes |
| M2 | 0.0214 | 0.0213 | yes |
| G2 | −0.0203 | −0.0203 | yes |
| G4 | 0.0599 | 0.0599 | yes |
| G7 | 0.2042 | 0.2042 | yes |
| G8 | −0.2962 | −0.2962 | yes |
| G6 | 0.0242 | 0.0242 | yes |
| G1 | 0.2125 | 0.2125 | yes |
| G3 | 0.1076 | 0.1076 | yes |
| G5 | – | – | yes |
| T1 | 0.1455 | 0.1456 | yes |
| T2 | −0.0509 | −0.0510 | yes |
| T3 | 0.5651 | 0.5651 | yes |
| H1 | 0.3211 | 0.3211 | yes |
| H2 | 0.3228 | 0.3227 | yes |
| H4 | 0.2776 | 0.2776 | yes |
| H6 | 0.1445 | 0.1445 | yes |
| H8 | 0.0826 | 0.0805 | yes |
| H3 | 0.0377 | 0.0376 | yes |
| H5 | 0.1168 | 0.1168 | yes |
| H7 | 0.1015 | 0.1015 | yes |
| H9 | 0.0235 | 0.0235 | yes |
| K1 | 0.0484 | 0.0484 | yes |
| K2 | 0.6057 | 0.6057 | yes |
| K3 | 0.3639 | 0.3639 | yes |
| K4 | 0.3545 | 0.3545 | yes |


## A10. Protocols of version 11

### Protocol E019/E020: prospective test of the "missing element, then ensemble" rule

Status: **pre-registered, confirmatory for the rule; same source dataset as E014.** Committed and tagged `protocol-E019` before any model output on these structures exists. It is a test on new structures and new chemical systems of OpenCSP, **not** a test on a third dataset.

**Seen so far:** all E014 results, from which the rule was formed; geometry and DFT labels of the archive (used for sampling only). **Not seen:** any prediction on the new sample.

#### Rule (frozen)
1. Flag a structure if it contains an element with fewer than 5 atoms in the 5,000-frame MPtrj latent reference.
2. Rank all flagged structures above all others. Within each group rank by ensemble spread: the standard deviation of energy per atom over MACE-MP-0 small, medium and large.

#### Sample
Every chemical system used in E014 (offset, development, test) or present in Alexandria-HP is excluded. One structure per chemical system, 5,000 in all, 500 per pressure bin (0–20 … 80–100 GPa) in each of two strata:
- **U:** chemical system absent from MPtrj. **K:** chemical system present in MPtrj.
Unlike E014, lanthanide content is **not** balanced, so chemistry follows the archive. Seed 20261250.

#### Quantities
Energy error of MACE medium after the per-element offsets of E014 (Huber, fitted on the E014 offset set; nothing is refitted). Structures with an element lacking an offset are dropped and counted. B is the mean within-bin Spearman correlation. Ties in top-fraction metrics are broken at random (20 draws, seed 20261252).

**E020, enriched reference.** The latent distance is recomputed with the 5,000 reference frames plus **every** MPtrj frame that contains an under-covered element. This asks whether latent distance still detects noble-gas failures once those elements are covered.

#### Primary decisions (5; family-wise 5%, intervals at 1 − 0.05/5; 4,000 bootstrap resamples over structures, which are unique chemical systems; seed 20261251)
| ID | Statement | Supported if |
|---|---|---|
| R1 | Rule beats latent distance in U | lower bound of B(rule) − B(u) > 0 |
| R2 | Rule beats latent distance in K | same, in K |
| R3 | Among unflagged structures (U and K), ensemble spread beats latent distance | lower bound > 0 |
| R4 | The rule finds 80% of the worst 5% per bin with fewer structures than random | upper bound of the share needed < 0.80 |
| R5 | Covering the missing elements lowers the latent distance's correlation in U | lower bound of B(u) − B(u enriched) > 0 |

**The rule counts as validated on OpenCSP only if R1, R2 and R4 are all supported.** A bound on the opposite side is "contradicted"; otherwise "inconclusive".

#### Secondary
Rule against ensemble spread alone and against the flag alone; results by class and bin; flagged structures only; worst 1% and errors > 1 eV/atom; least-squares and least-absolute-deviation offsets; model force size for force errors. Compression strain is not computed here (cost; it had no value in E014).


### Protocol for version 11: E021–E026

Status: frozen with tag `protocol-V11` before any model is run on the new samples. Development used only data already seen (E014, E019; `guard_dev.py`, `results/guard_dev.json`).

#### E021 Controlled comparison of shifts
One factor changes at a time as far as the available data allow. This is **controlled diagnosis, not causal proof**.

| Factor changed | Held fixed | Data |
|---|---|---|
| Chemistry (system in MPtrj or not) | generator, reference | within Alexandria; within OpenCSP (E019, no under-covered element) |
| Pressure | materials, generator, reference | Alexandria |
| DFT reference | materials, nearly geometry | Alexandria and WBM-MatPES (E017) |
| Generator and reference together | chemical system, pressure | **new matched pairs** |
| Generator, with a training-like reference | – | OMat24 (E024) against OpenCSP |
| Cell size; residual force | generator, reference | strata of OpenCSP |

**Matched pairs:** every Alexandria test-split chemical system that also occurs in OpenCSP at 40–60 or 80–100 GPa, one OpenCSP structure per system and bin, paired with the E018 material at 50 or 100 GPa. Model strain S_iso on both sides. Errors: OpenCSP with the E014 offsets; Alexandria raw (primary) and with per-element offsets removed (sensitivity).
- **M1:** strain ranks errors better on Alexandria than on OpenCSP for the same systems and pressures (difference of mean within-bin Spearman, paired bootstrap over systems). **M2:** the same for latent distance.

#### E022 Calibration (stored predictions; exploratory, except the prospective part in E024/E025)
Split-conformal 90% intervals on |energy error| of MACE medium: global; per pressure; per chemistry class; per pressure × class; transferred to another reference, to unseen chemical systems and to OpenCSP; local recalibration with 50–1,000 labels of the target; adaptive conformal inference on a stream that switches domain. Coverage, median width, interval score and worst-subgroup coverage are reported together. Coverage guarantees hold only under exchangeability, so none is claimed for transfers.

#### E023 Uncertainty benchmark
Signals from three MACE-MP-0 members: energy spread; mean and **largest atomic** force disagreement (local atomic uncertainty); pressure spread; latent distance (max, mean); model force size; pressure. Compared with the framework below. Cost is reported. Not available: matched deep ensembles (needs training).

#### E024 and E025 PRESSURE-GUARD, prospective
**Data.**
- **E024, OMat24** (second external dataset; VASP PBE, rattled structures; test and validation files only): one structure per chemical system, none in Alexandria-HP; at most 40 atoms. Pressure bins 0–10, 10–20, 20–40, 40–150 GPa with 1,000 test and 125 calibration structures each; 2,000 others with |P| ≤ 5 GPa fit the offsets (Huber).
- **E025, OpenCSP:** 3,500 chemical systems not used in E014, E019 or E021, natural mix over 0–100 GPa; 500 calibration, 3,000 test. Offsets from E014.

**Framework (frozen).** Failure: energy error > 1 eV/atom (severe) for ranking; > 0.5 eV/atom (large) for acceptance.
1. *Score.* **Simple guard:** logistic model on the under-covered-element flag, log ensemble spread and their product. **Learned guard (primary; best on development data):** boosted trees on flag, log ensemble spread, log largest atomic force disagreement, log pressure spread, model pressure, atom count and log latent distance. Both fitted on E014 test + E019. Files and hashes in `results/guard_frozen.json`.
2. *DFT tier:* highest scores up to the budget.
3. *Accept tier:* the largest set of lowest scores for which the calibration structures show a large-error rate ≤ 10% with 90% confidence (Clopper–Pearson bound, fixed-sequence testing from the strictest threshold on a grid of 5% steps).
4. *Review tier:* the rest.

**Primary decisions (8; family-wise 5%, intervals at 1 − 0.05/8; 4,000 bootstrap resamples)**

| ID | Statement | Data | Supported if |
|---|---|---|---|
| G1 | Learned guard finds more severe errors at a 10% budget than ensemble spread | OpenCSP | lower bound of the recall difference > 0 |
| G2 | same | OMat24 | same |
| G3 | Simple guard finds more severe errors at a 20% budget than ensemble spread | OpenCSP | same |
| G4 | Learned guard has a higher AUROC for severe errors than latent distance | OMat24 | lower bound of the difference > 0 |
| G5 | Accepted structures contain at most 10% large errors (learned guard) | OpenCSP | upper adjusted bound of the rate ≤ 0.10, or estimate ≤ 0.10 ("met, not established") |
| G6 | same | OMat24 | same |
| G7 | Ensemble spread ranks energy errors better than latent distance (no under-covered element) | OMat24 | lower bound > 0 |
| G8 | Model strain ranks energy errors better than latent distance | OMat24 | lower bound > 0; upper bound < 0 is "contradicted" |

If severe errors number fewer than 30 in a dataset, the severe threshold there is the 95th percentile of the error, and this is stated.
**The framework is called validated only on datasets where the learned or simple guard beats ensemble spread in its primary decision and the acceptance criterion is met.** Failure on OMat24 will be reported as failure to transfer.

**Secondary:** budgets of 1–50% for random, pressure, strain (OMat24), latent distance, ensemble spread and both guards; AUROC, AUPRC, precision, false-alarm rate; thresholds 0.1, 0.25, 0.5, 1 and 2 eV/atom; error rate left after the DFT tier; tiers by dataset; conformal transfer.
**Not attempted:** detection lead time (no prediction trajectories) and structural collapse (too few relaxations).

#### E026 Swap of training data, same architecture
MACE-OMAT-0 medium (trained on OMat24) on 1,250 E014 offset and 2,500 E014 test structures (250 per bin and class; random, seed 20261264; reduced from all 7,500 because the model is slow), with its own offsets and its own latent reference (5,000 random OMat24 training frames from the local 1M subset, seed 20261263).
- **T1:** latent distance stays weak (< 0.30) where every element has at least 5 reference atoms. **T2:** model strain (from MACE medium) stays below 0.10. **T3:** the disagreement between the two models, after offset alignment, ranks the MP-trained model's errors better than the three-member ensemble spread. Intervals at 1 − 0.05/3. OMat24 overlaps the chemistry and possibly the compositions of OpenCSP; this is stated.

#### Notes before freezing
- A speed test ran MACE medium and MACE-OMAT-0 on 15 E024 structures after the guards had been fitted and before this tag. Five energies per model were printed; no label was read.
- In the learned guard an infinite latent distance is replaced by the largest finite value in the same sample.
- E022 uses stored predictions and is exploratory. Its prospective part is the acceptance criterion (G5, G6) and the conformal transfer to E024 and E025.


### Amendment 1 to protocol V11

Written while E025 was being scored, before any V11 analysis was run and before any label was compared with a model output. The eight decisions and the frozen code do not change.

1. **Overlap.** 233 of the 6,500 OMat24 chemical systems (all roles) also occur in E014 and 284 in E019, the data on which the guards were fitted. The structures and labels differ (other generator, other DFT code). A sensitivity analysis repeats G2, G4, G6, G7 and G8 without these systems. It cannot change a verdict; a different sign or a lost acceptance criterion will be reported next to the main result.
2. **Parent crystals.** OMat24 structures start from Alexandria PBE crystals. E024 is called a second dataset and not an independent source of structures.
3. **Independent check.** `audit/check_v11.py` was committed before any V11 analysis. On E019 data its signals agree with the project code exactly. Learned-guard scores differed for 31 of 5,000 structures because of rounding of log(0) floors; the check now uses the same rounding.


### Amendment 2 to protocol V11: disagreement between architectures (E027)

Written while the V11 samples were being scored. At this moment no V11 analysis has been run, no label of E024 or E025 has been compared with any model output, and CHGNet has not been run on E019, E024 or E025. The original decisions G1–G8 stay unchanged and are reported as the original test.

**Reason.** The exploratory benchmark E023 found that the disagreement between MACE-MP-0 medium and CHGNet ranks MACE's errors much better than the spread of three MACE models: 0.53 against 0.31 on E014 without missing elements, and 0.67 against 0.52 on Alexandria. Both models were trained on MPtrj and differ in architecture. This is a finding on data already seen, so it is tested here on new data. Disagreement between different pretrained models is not a new idea (Liu *et al.*, arXiv:2507.21297); what is tested is whether it survives compression and a change of dataset.

**Signal.** *Cross-model disagreement*: absolute difference of the energies per atom of CHGNet and MACE medium, after removing per-element offsets fitted by Huber regression to the same difference on the low-pressure offset structures of that dataset. No DFT label enters.

**Cross-model guard.** The learned guard of the main protocol with log disagreement as an additional input, refitted on the E014 test structures only (`cross_freeze.py`; hashes in `results/guard_cross_frozen.json`). Accept tier: same rule, same calibration structures.

**Decisions** (nine; own family at 5%, intervals at 1 − 0.05/9; 4,000 bootstrap resamples; same failure thresholds as the main protocol)

| ID | Statement | Data |
|---|---|---|
| H1 | Disagreement ranks energy errors better than ensemble spread (within-bin Spearman) | E019 |
| H2 | same | E025, OpenCSP |
| H3 | same | E024, OMat24 |
| H4 | Disagreement finds more severe errors at a 10% budget than ensemble spread | E025 |
| H5 | same | E024 |
| H6 | Cross-model guard finds more severe errors at a 10% budget than the learned guard | E025 |
| H7 | same | E024 |
| H8 | Structures accepted by the cross-model guard contain at most 10% large errors | E025 |
| H9 | same | E024 |

H1–H7 are supported if the lower adjusted bound is above 0, contradicted if the upper bound is below 0. H8 and H9 follow the wording of G5 and G6. H1 uses structures whose MACE errors are already known, so it counts as weaker evidence than H2–H7.

**Cost.** One prediction by CHGNet in addition to MACE medium, against two additional MACE models for the ensemble. The cross-model guard needs four models.


### Amendment 3 to protocol V11: corrected acceptance step on new data (E028)

Written on 2026-12-19, after E021, E024, E025 and E026 were read and before any E027 analysis. At this moment CHGNet has scored part of the E025 structures; none of those outputs has been compared with a label or with a MACE output. The decisions G1–G8, T1–T3, M1–M2 and H1–H9 and their verdicts stay unchanged and will be reported as they are.

**Reason.** In E025 the acceptance tier of PRESSURE-GUARD was empty. A post hoc analysis showed why: the procedure starts with the strictest 5% of 500 calibration structures, 25 in all, where one large error is enough to fail. A corrected procedure must be tested on data that did not suggest the correction.

**Data.** 4,000 chemical systems of OpenCSP not used in E014, E019, E021 or E025 and absent from Alexandria-HP; one structure each, natural mix over 0–100 GPa, seed 20261280. The first 1,000 are for calibration, the other 3,000 for testing. Offsets from E014. The generator and the DFT reference are the same as in development, so E028 tests new chemical systems and not a new generator.

**Frozen procedure.** Score: the cross-model guard of Amendment 2, unchanged (file hashes in `results/guard_cross_frozen.json`). Acceptance:
1. start with the 10% of calibration structures that have the lowest scores (100 structures), then widen in steps of 5%;
2. stop at the first step where the one-sided 90% Clopper–Pearson bound of the large-error rate (> 0.5 eV/atom) exceeds **8%**; keep the last step that passed.

The calibration limit is 8% and the claim tested is 10%. The margin is deliberate: a limit equal to the claim would leave the test with little power.

**Decisions** (four; own family at 5%, intervals at 1 − 0.05/4; 4,000 bootstrap resamples)

| ID | Statement | Supported if |
|---|---|---|
| K1 | Accepted structures contain at most 10% large errors | upper adjusted Clopper–Pearson bound ≤ 0.10; estimate ≤ 0.10 only: "met, not established" |
| K2 | At least 20% of the structures are accepted | lower adjusted bound > 0.20 |
| K3 | The cross-model guard finds more severe errors (> 1 eV/atom) at a 10% budget than ensemble spread | lower adjusted bound of the recall difference > 0 |
| K4 | Cross-model disagreement ranks energy errors better than ensemble spread (within-bin Spearman) | lower adjusted bound > 0 |

**The corrected framework is called validated for new chemical systems from the same generator only if K1, K2 and K3 are all supported.** E028 cannot show transfer to another generator or reference; G2 and H3, H5, H7, H9 speak to that.

**Secondary, no verdict:** the same procedure with the learned guard, the simple guard, ensemble spread, disagreement alone and latent distance; severe errors inside the accepted tier; accepted error rate by pressure bin, by number of elements, and by missing element; recall at 1–50% budgets.

If severe errors number fewer than 30 in the test set, the threshold for K3 is the 95th percentile of the error. Structures on which a model fails are counted and kept with the median disagreement, as in E027. The analysis is run once, after E027. No further experiment will be added to version 11 in reaction to its result.



# Part B. Experiments E013–E018


# Part A. Extension

## B1. Claims changed since version 9

| v9 claim | v10 | Reason |
|---|---|---|
| Strain is the better warning for non-lanthanide compounds | **Restricted to Alexandria** | Contradicted on OpenCSP (E014, V2) |
| Uncertainty is weak for non-lanthanide compounds | Restated: weak within covered chemistry; strong only through missing elements | V1 contradicted; explained post hoc |
| Uncertainty is the better warning for lanthanide compounds | **Withdrawn** | E018: strain better with 1,777 materials |
| Uncertainty catches 96% of catastrophic errors | **Restricted** to MACE medium on Alexandria | 6% of the worst 1% on OpenCSP; weaker for MACE small and CHGNet |
| Uncertainty adds little beyond strain | **Restricted** to latent distance on Alexandria | Ensemble adds +0.10 (E013); V4 |
| Lanthanide rise depends on the alignment estimator | **Removed** | E017: offsets fitted to labels, not model errors |
| ORB-v3's head ranks force errors well | Kept, with a caveat | Force error equals the model's own force at relaxed geometries |
| Calibration does not transfer across references | Kept and extended | Also fails on OpenCSP |
| – | **New:** the ranking of signals depends on the dataset | E014 |
| – | **New (post hoc):** missing-element flag, then ensemble spread | E014 diagnostics |



## B2. External validation (E014)


**Table B1. Seven decisions: 95% and adjusted intervals.**

| ID | Estimate | 95% interval | Adjusted interval | n | Verdict |
|---|---|---|---|---|---|
| V1 | +0.383 | [0.345, 0.418] | [0.332, 0.431] | 2500 | contradicted |
| V2 | −0.435 | [−0.492, −0.375] | [−0.516, −0.354] | 2500 | contradicted |
| V3 | −0.402 | [−0.455, −0.345] | [−0.479, −0.324] | 2500 | supported |
| V4 | +0.330 | [0.295, 0.365] | [0.280, 0.377] | 5000 | supported |
| V5 | −0.219 | [−0.260, −0.179] | [−0.273, −0.164] | 5000 | contradicted |
| V6 | −0.060 | [−0.143, 0.000] | [−0.179, 0.019] | 5000 | inconclusive |
| V7 | −0.151 | [−0.188, −0.115] | [−0.201, −0.104] | 5000 | contradicted |


**Table B2. Error of MACE-MP-0 medium after offset alignment (meV/atom), by pressure bin (GPa).**

| Group | Statistic | 0–20 | 20–40 | 40–60 | 60–80 | 80–100 |
|---|---|---|---|---|---|---|
| all | mean | 209 | 311 | 417 | 602 | 1057 |
| all | median | 125 | 185 | 236 | 327 | 381 |
| non-lanthanide | mean | 202 | 325 | 396 | 585 | 752 |
| non-lanthanide | median | 128 | 192 | 222 | 338 | 385 |
| lanthanide | mean | 216 | 297 | 438 | 619 | 1361 |
| lanthanide | median | 124 | 183 | 255 | 317 | 375 |


**Table B3. Mean within-bin Spearman correlation by target and cell size (number of atoms n).**

| Group | n | Energy: latent | strain | ensemble | Force: latent | strain | ensemble | Pressure: latent | strain | ensemble |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 5000 | 0.36 | −0.05 | 0.21 | 0.24 | 0.03 | 0.17 | 0.42 | −0.14 | 0.19 |
| non-lanthanide | 2500 | 0.38 | −0.05 | 0.19 | 0.24 | 0.03 | 0.16 | 0.45 | −0.17 | 0.16 |
| lanthanide | 2500 | 0.34 | −0.07 | 0.23 | 0.25 | 0.03 | 0.19 | 0.38 | −0.12 | 0.22 |
| n ≤ 10 | 1592 | 0.33 | −0.06 | 0.18 | 0.24 | −0.01 | 0.17 | 0.41 | −0.17 | 0.16 |
| n = 11–14 | 2260 | 0.39 | −0.07 | 0.19 | 0.21 | 0.04 | 0.17 | 0.44 | −0.17 | 0.17 |
| n > 14 | 1148 | 0.34 | −0.01 | 0.26 | 0.30 | 0.05 | 0.21 | 0.39 | −0.07 | 0.25 |


**Table B4. Sensitivity to the offset estimator (energy).**

| Estimator | Group | Latent | Strain | Ensemble |
|---|---|---|---|---|
| Huber (primary) | all | 0.36 | −0.05 | 0.21 |
| Huber (primary) | non-lanthanide | 0.38 | −0.05 | 0.19 |
| Huber (primary) | lanthanide | 0.34 | −0.07 | 0.23 |
| least squares | all | 0.34 | −0.05 | 0.20 |
| least squares | non-lanthanide | 0.36 | −0.05 | 0.18 |
| least squares | lanthanide | 0.32 | −0.07 | 0.21 |
| least absolute deviation | all | 0.36 | −0.05 | 0.21 |
| least absolute deviation | non-lanthanide | 0.38 | −0.06 | 0.19 |
| least absolute deviation | lanthanide | 0.33 | −0.06 | 0.23 |
| Huber, all pressures | all | 0.31 | −0.00 | 0.26 |
| Huber, all pressures | non-lanthanide | 0.33 | 0.00 | 0.23 |
| Huber, all pressures | lanthanide | 0.27 | −0.03 | 0.28 |

"Huber, all pressures" fits offsets to the development set at all pressures. With it, ensemble spread and latent distance are about equal for lanthanide compounds.

**Table B5. Coverage of 90% intervals calibrated on Alexandria.**

| OpenCSP bin (GPa) | Alexandria pressure | Constant width | Scaled by latent distance |
|---|---|---|---|
| 0–20 | 0 | 0.26 | 0.77 |
| 20–40 | 25 | 0.33 | 0.70 |
| 40–60 | 50 | 0.50 | 0.77 |
| 60–80 | 75 | 0.67 | 0.85 |
| 80–100 | 100 | 0.78 | 0.91 |

No model failed on any structure. 94 of 7,000 strain solutions reached the volume limit. Out-of-sample alignment residual at low pressure: median 122 meV/atom (Huber).

## B3. Post hoc diagnostics of E014


**Table B6. Structures with finite latent distance (no noble gas).**

| Group | Share with infinite value | Median error, infinite (eV/atom) | Median error, finite | Flag alone | Latent, finite | Strain, finite | Ensemble − latent |
|---|---|---|---|---|---|---|---|
| all | 0.25 | 0.56 | 0.18 | 0.39 | 0.14 [0.11, 0.18] | 0.10 | +0.17 [0.13, 0.20] |
| non-lanthanide | 0.30 | 0.52 | 0.16 | 0.41 | 0.13 [0.08, 0.18] | 0.13 | +0.19 [0.14, 0.25] |
| lanthanide | 0.20 | 0.61 | 0.19 | 0.37 | 0.15 [0.10, 0.19] | 0.05 | +0.15 [0.10, 0.19] |


**Table B7. Missing-element flag followed by ensemble spread.**

| Data and group | Latent | Strain | Ensemble | Flag + ensemble | Flag + ensemble − latent [95%] | − strain [95%] |
|---|---|---|---|---|---|---|
| OpenCSP, all | 0.36 | −0.05 | 0.21 | 0.46 | +0.10 [0.08, 0.12] | +0.51 [0.47, 0.55] |
| OpenCSP, N | 0.38 | −0.05 | 0.19 | 0.48 | +0.10 [0.07, 0.12] | +0.53 [0.48, 0.59] |
| OpenCSP, L | 0.34 | −0.07 | 0.23 | 0.44 | +0.10 [0.07, 0.13] | +0.50 [0.45, 0.55] |
| OpenCSP, finite | 0.14 | 0.10 | 0.31 | 0.31 | +0.17 [0.13, 0.20] | +0.21 [0.17, 0.25] |
| Alexandria, all | 0.38 | 0.48 | 0.52 | 0.50 | +0.13 [0.10, 0.15] | +0.02 [0.01, 0.04] |
| Alexandria, N | 0.26 | 0.48 | 0.50 | 0.49 | +0.23 [0.19, 0.27] | +0.01 [−0.02, 0.04] |
| Alexandria, L | 0.43 | 0.48 | 0.51 | 0.49 | +0.06 [0.04, 0.09] | +0.01 [−0.01, 0.04] |
| Alexandria, finite | 0.39 | 0.48 | 0.52 | 0.52 | +0.13 [0.11, 0.15] | +0.04 [0.02, 0.06] |


**Table B8. Alexandria, by presence of the chemical system in MPtrj.**

| Group | Materials | Latent | Strain (DFT) |
|---|---|---|---|
| absent, non-lanthanide | 776 | 0.20 [0.14, 0.25] | 0.42 [0.37, 0.46] |
| absent, lanthanide | 1351 | 0.41 [0.37, 0.44] | 0.46 [0.43, 0.49] |
| present, non-lanthanide | 873 | 0.29 [0.23, 0.35] | 0.52 [0.47, 0.56] |
| present, lanthanide | 640 | 0.47 [0.41, 0.52] | 0.52 [0.47, 0.57] |


**Table B9. OpenCSP, by quartile of DFT force.**

| Quartile | Median RMS force (eV/Å) | Median error (eV/atom) | Latent | Strain |
|---|---|---|---|---|
| 1 | 0.14 | 0.24 | 0.35 | −0.10 |
| 2 | 0.36 | 0.23 | 0.34 | −0.03 |
| 3 | 0.63 | 0.22 | 0.39 | −0.03 |
| 4 | 1.23 | 0.21 | 0.36 | −0.07 |


**Table B10. Top-fraction metrics with random tie-breaking.**

| Structures | Failure | Events | Signal | Recall at 10% | Precision at 10% | Share needed for 80% |
|---|---|---|---|---|---|---|
| all | worst 1% per bin | 50 | latent distance | 0.06 | 0.01 | 0.91 |
| all | worst 1% per bin | 50 | model strain | 0.06 | 0.01 | 0.91 |
| all | worst 1% per bin | 50 | ensemble spread | 0.42 | 0.04 | 0.30 |
| all | worst 1% per bin | 50 | flag, then ensemble | 0.08 | 0.01 | 0.47 |
| all | worst 5% per bin | 250 | latent distance | 0.17 | 0.09 | 0.88 |
| all | worst 5% per bin | 250 | model strain | 0.07 | 0.04 | 0.96 |
| all | worst 5% per bin | 250 | ensemble spread | 0.26 | 0.13 | 0.65 |
| all | worst 5% per bin | 250 | flag, then ensemble | 0.19 | 0.10 | 0.50 |
| all | > 1 eV/atom | 645 | latent distance | 0.23 | 0.29 | 0.70 |
| all | > 1 eV/atom | 645 | model strain | 0.10 | 0.13 | 0.95 |
| all | > 1 eV/atom | 645 | ensemble spread | 0.16 | 0.21 | 0.77 |
| all | > 1 eV/atom | 645 | flag, then ensemble | 0.23 | 0.30 | 0.47 |
| all | > 100 meV/atom | 3679 | latent distance | 0.12 | 0.90 | 0.76 |
| all | > 100 meV/atom | 3679 | model strain | 0.11 | 0.82 | 0.82 |
| all | > 100 meV/atom | 3679 | ensemble spread | 0.12 | 0.86 | 0.78 |
| all | > 100 meV/atom | 3679 | flag, then ensemble | 0.12 | 0.90 | 0.75 |
| no noble gas | worst 1% per bin | 39 | latent distance | 0.38 | 0.04 | 0.92 |
| no noble gas | worst 1% per bin | 39 | model strain | 0.08 | 0.01 | 0.95 |
| no noble gas | worst 1% per bin | 39 | ensemble spread | 0.41 | 0.04 | 0.32 |
| no noble gas | worst 1% per bin | 39 | flag, then ensemble | 0.41 | 0.04 | 0.32 |
| no noble gas | worst 5% per bin | 189 | latent distance | 0.25 | 0.13 | 0.91 |
| no noble gas | worst 5% per bin | 189 | model strain | 0.11 | 0.05 | 0.92 |
| no noble gas | worst 5% per bin | 189 | ensemble spread | 0.26 | 0.13 | 0.48 |
| no noble gas | worst 5% per bin | 189 | flag, then ensemble | 0.26 | 0.13 | 0.48 |
| no noble gas | > 1 eV/atom | 298 | latent distance | 0.23 | 0.18 | 0.89 |
| no noble gas | > 1 eV/atom | 298 | model strain | 0.13 | 0.10 | 0.86 |
| no noble gas | > 1 eV/atom | 298 | ensemble spread | 0.21 | 0.17 | 0.55 |
| no noble gas | > 1 eV/atom | 298 | flag, then ensemble | 0.21 | 0.17 | 0.55 |
| no noble gas | > 100 meV/atom | 2561 | latent distance | 0.12 | 0.81 | 0.78 |
| no noble gas | > 100 meV/atom | 2561 | model strain | 0.12 | 0.79 | 0.80 |
| no noble gas | > 100 meV/atom | 2561 | ensemble spread | 0.12 | 0.85 | 0.76 |
| no noble gas | > 100 meV/atom | 2561 | flag, then ensemble | 0.12 | 0.85 | 0.76 |


## B4. Other models and an ensemble (E013)


**Table B11. Energy mean absolute error on the Alexandria test split (meV/atom).**

| Model | 0 GPa | 25 | 50 | 75 | 100 | 125 | 150 |
|---|---|---|---|---|---|---|---|
| CHGNet | 54 | 72 | 96 | 162 | 257 | 377 | 530 |
| MACE small | 32 | 52 | 101 | 189 | 330 | 575 | 1002 |
| MACE ensemble | 27 | 47 | 94 | 199 | 400 | 782 | 1423 |
| MACE medium | 31 | 50 | 98 | 219 | 480 | 1053 | 2018 |


**Table B12. Correlation of the uncertainty with the error, by pressure.**

| Model | Class | 25 GPa | 50 | 75 | 100 | 125 | 150 |
|---|---|---|---|---|---|---|---|
| CHGNet | non-lanthanide | 0.19 | 0.29 | 0.42 | 0.54 | 0.62 | 0.67 |
| CHGNet | lanthanide | 0.11 | 0.19 | 0.45 | 0.58 | 0.65 | 0.70 |
| MACE small | non-lanthanide | 0.24 | 0.27 | 0.32 | 0.34 | 0.34 | 0.36 |
| MACE small | lanthanide | 0.28 | 0.39 | 0.43 | 0.44 | 0.46 | 0.48 |
| MACE ensemble | non-lanthanide | 0.35 | 0.45 | 0.48 | 0.56 | 0.59 | 0.63 |
| MACE ensemble | lanthanide | 0.28 | 0.41 | 0.58 | 0.62 | 0.69 | 0.74 |
| MACE medium | non-lanthanide | 0.27 | 0.24 | 0.23 | 0.24 | 0.26 | 0.30 |
| MACE medium | lanthanide | 0.15 | 0.32 | 0.47 | 0.53 | 0.55 | 0.56 |


**Table B13. Increments.**

| Model | Class | Uncertainty beyond strain [95%] | Strain beyond uncertainty [95%] |
|---|---|---|---|
| CHGNet | all | +0.004 [0.002, 0.006] | +0.112 [0.095, 0.129] |
| CHGNet | non-lanthanide | +0.003 [0.000, 0.005] | +0.128 [0.100, 0.156] |
| CHGNet | lanthanide | +0.001 [−0.001, 0.003] | +0.093 [0.073, 0.113] |
| MACE small | all | +0.055 [0.044, 0.066] | +0.102 [0.086, 0.118] |
| MACE small | non-lanthanide | +0.057 [0.039, 0.074] | +0.200 [0.170, 0.232] |
| MACE small | lanthanide | +0.057 [0.041, 0.073] | +0.029 [0.017, 0.041] |
| MACE ensemble | all | +0.101 [0.089, 0.113] | +0.038 [0.030, 0.046] |
| MACE ensemble | non-lanthanide | +0.092 [0.073, 0.112] | +0.045 [0.031, 0.058] |
| MACE ensemble | lanthanide | +0.085 [0.070, 0.100] | +0.042 [0.031, 0.053] |
| MACE medium | all | +0.047 [0.037, 0.056] | +0.148 [0.129, 0.166] |
| MACE medium | non-lanthanide | +0.053 [0.039, 0.067] | +0.276 [0.239, 0.314] |
| MACE medium | lanthanide | +0.026 [0.015, 0.036] | +0.076 [0.059, 0.094] |


**Table B14. Recall of the worst 1% in the top decile.**

| Model | Signal | 25 GPa | 50 GPa | 75 GPa | 100 GPa | 125 GPa | 150 GPa |
|---|---|---|---|---|---|---|---|
| CHGNet | uncertainty | 0.30 | 0.70 | 0.92 | 0.92 | 0.89 | 0.86 |
| CHGNet | strain | 0.46 | 0.89 | 1.00 | 1.00 | 1.00 | 0.97 |
| MACE small | uncertainty | 0.38 | 0.38 | 0.57 | 0.78 | 0.68 | 0.62 |
| MACE small | strain | 0.30 | 0.68 | 0.62 | 0.38 | 0.19 | 0.24 |
| MACE ensemble | uncertainty | 0.78 | 0.81 | 0.92 | 1.00 | 1.00 | 1.00 |
| MACE ensemble | strain | 0.30 | 0.70 | 0.59 | 0.62 | 0.57 | 0.62 |
| MACE medium | uncertainty | 0.46 | 0.38 | 0.78 | 0.97 | 1.00 | 1.00 |
| MACE medium | strain | 0.38 | 0.57 | 0.68 | 0.62 | 0.59 | 0.62 |


## B5. Lanthanide test (E018)


**Table B15. Correlation with three versions of the error.**

| Class | Error | Signal | 50 GPa | 100 | 150 |
|---|---|---|---|---|---|
| non-lanthanide | energy error | latent | 0.22 | 0.22 | 0.28 |
| non-lanthanide | energy error | model strain | 0.35 | 0.51 | 0.48 |
| non-lanthanide | energy error | DFT strain | 0.38 | 0.56 | 0.58 |
| non-lanthanide | offsets removed | latent | 0.22 | 0.18 | 0.16 |
| non-lanthanide | offsets removed | model strain | 0.26 | 0.27 | 0.19 |
| non-lanthanide | offsets removed | DFT strain | 0.30 | 0.36 | 0.35 |
| non-lanthanide | growth since 0 GPa | latent | 0.03 | 0.12 | 0.23 |
| non-lanthanide | growth since 0 GPa | model strain | 0.48 | 0.56 | 0.51 |
| non-lanthanide | growth since 0 GPa | DFT strain | 0.47 | 0.58 | 0.60 |
| lanthanide | energy error | latent | 0.29 | 0.49 | 0.52 |
| lanthanide | energy error | model strain | 0.35 | 0.62 | 0.64 |
| lanthanide | energy error | DFT strain | 0.35 | 0.58 | 0.60 |
| lanthanide | offsets removed | latent | 0.18 | 0.37 | 0.43 |
| lanthanide | offsets removed | model strain | 0.18 | 0.31 | 0.38 |
| lanthanide | offsets removed | DFT strain | 0.21 | 0.32 | 0.39 |
| lanthanide | growth since 0 GPa | latent | 0.27 | 0.47 | 0.52 |
| lanthanide | growth since 0 GPa | model strain | 0.42 | 0.63 | 0.65 |
| lanthanide | growth since 0 GPa | DFT strain | 0.40 | 0.58 | 0.60 |


**Table B16. Lanthanide difference (strain − latent) without one element, and for one element alone.**

| Element | Left out | Alone | Materials alone |
|---|---|---|---|
| Ce | +0.11 | −0.04 | 130 |
| Dy | +0.09 | +0.18 | 202 |
| Er | +0.10 | +0.03 | 213 |
| Eu | +0.11 | −0.04 | 64 |
| Gd | +0.11 | +0.01 | 103 |
| Ho | +0.09 | +0.16 | 229 |
| La | +0.11 | +0.08 | 196 |
| Lu | +0.10 | +0.08 | 61 |
| Nd | +0.09 | +0.15 | 208 |
| Pm | +0.10 | +0.14 | 214 |
| Pr | +0.11 | +0.05 | 223 |
| Sm | +0.11 | +0.05 | 205 |
| Tb | +0.11 | +0.03 | 214 |
| Tm | +0.10 | +0.08 | 186 |
| Yb | +0.10 | – | < 50 |


## B6. Selective DFT (E015 and E014)


Status: **exploratory** (stored predictions, reused Alexandria test split). The same comparison is pre-specified as secondary in E014 on unseen data; see the external section below.
Code `e015_e016.py`, output `results/E015_E016.json`. 3,640 materials per pressure, 3,193 chemical systems, 25–150 GPa.

**Setup.** At each pressure, structures are ranked by a score and the top fraction is sent to DFT. Metrics are averaged over pressures with at least 5 events. Fitted scores use the calibration split only. Intervals: 95%, 300 resamples of chemical systems. Random selection needs 80% of structures to catch 80% of failures.

### MACE-MP-0: share of structures needed to catch 80% of failures

| Failure definition | Events | Prevalence | u | strain (DFT volumes) | lookup (needs labels) | u + strain |
|---|---|---|---|---|---|---|
| > 25 meV/atom | 18,386 | 84% | 0.78 | 0.77 | 0.77 | 0.77 [0.76, 0.77] |
| > 100 meV/atom | 12,220 | 56% | 0.70 | 0.69 | 0.64 | 0.65 [0.63, 0.66] |
| > 1 eV/atom (≥ 75 GPa) | 2,527 | 17% | 0.35 | 0.35 | 0.37 | **0.31 [0.24, 0.33]** |
| worst 5% at each pressure | 1,092 | 5% | 0.23 | 0.33 | 0.23 | **0.21 [0.19, 0.23]** |
| > 10 eV/atom (125–150 GPa) | 185 | 2.5% | **0.05 [0.04, 0.06]** | 0.12 | 0.06 | 0.06 |

### ORB-v3

| Failure definition | u | strain | lookup | u + strain |
|---|---|---|---|---|
| > 100 meV/atom | 0.81 | 0.73 | **0.51** | 0.70 |
| worst 5% | 0.77 | 0.44 | **0.20** | 0.40 |

### Findings
1. **No useful saving at 25 meV/atom.** Most compressed structures exceed it, so every method sits within 3 points of random. This is a property of the threshold, not only of the scores.
2. **Savings appear only for severe errors.** For errors above 1 eV/atom, u + strain beats strain alone by 3–6 points of budget.
3. **Uncertainty's clearest use is the extreme tail** of MACE-MP-0. Precision in the top decile is 24% at the two pressures where such errors mostly occur. The 8% in v9 averages over pressures with no events.
4. **ORB-v3's confidence head has no selection value for energy errors.** A composition lookup does, but it needs DFT labels at that pressure.
5. A composition-only compression estimate (no DFT, no model) is no better than random.

### External data (E014, OpenCSP; secondary, with post hoc random tie-breaking)

Share of structures needed to catch 80% of failures (random: 80%):

| Failures | Events | Prevalence | Latent distance | Model strain | Ensemble spread | Missing-element flag, then ensemble |
|---|---|---|---|---|---|---|
| > 100 meV/atom | 3,679 | 74% | 0.76 | 0.82 | 0.78 | 0.75 |
| > 1 eV/atom | 645 | 13% | 0.70 | 0.95 | 0.77 | **0.47** |
| Worst 5% per bin | 250 | 5% | 0.88 | 0.96 | 0.65 | **0.50** |

- **The savings seen on Alexandria (0.21–0.35 for severe errors) do not transfer.** Strain and latent distance do no better, and often worse, than random for the worst 5%.
- The only sizeable saving comes from first sending structures with an element missing from the latent reference, then ranking by ensemble spread. This rule was made **after** seeing the data and needs a prospective test.

### Cost
Uncertainty or strain scoring costs about 0.3–0.7 s per structure on a laptop CPU. No DFT timings are available for these structures, so savings are given as fractions of structures, **not** CPU hours. Larger cells cost more DFT time, and that is not accounted for.

### Limits
One dataset, reused split, post-hoc thresholds. Strain uses DFT volumes, which a user does not have; E014 and E018 test a model-only version.


## B7. Force and pressure errors (E016)


Status: **exploratory** (stored predictions, reused test split). Code `e015_e016.py`. Values are within-pressure Spearman correlations averaged over 25–150 GPa; 21,840 structures. Intervals: 95%, 400 resamples.

| Model | Target | u | strain | lookup | u beyond strain |
|---|---|---|---|---|---|
| MACE-MP-0 | energy | 0.38 | 0.48 | 0.47 | +0.046 [0.037, 0.055] |
| MACE-MP-0 | force RMSE, all | 0.20 | 0.30 | 0.28 | +0.013 [0.007, 0.020] |
| MACE-MP-0 | force RMSE, non-zero only | 0.42 | 0.42 | 0.37 | +0.052 [0.045, 0.059] |
| MACE-MP-0 | pressure | 0.34 | 0.41 | 0.45 | +0.044 [0.033, 0.053] |
| ORB-v3 | energy | −0.01 | 0.19 | 0.52 | +0.022 [0.014, 0.030] |
| ORB-v3 | **force RMSE** | **0.58** | 0.26 | 0.30 | **+0.327 [0.296, 0.356]** |
| ORB-v3 | pressure | −0.22 | −0.20 | 0.55 | +0.072 [0.049, 0.095] |

### Correction added 2026-12-18 (post hoc, `e014_posthoc2.py`)
At DFT-relaxed geometries the DFT forces are almost zero (median RMS 0.001 eV/Å). The force error is therefore the model's own predicted force: their rank correlation is 1.00 (checked for MACE small; 25,480 structures). **A user can read this quantity directly, so a force uncertainty adds nothing practical here.** Finding 1 below describes what the confidence head encodes, not a useful capability. On unrelaxed OpenCSP structures, the size of the model's forces ranks MACE's force errors at 0.76, against 0.24 for latent distance.

### Findings
1. **ORB-v3's confidence head works for the quantity it was trained on.** It adds +0.33 beyond strain for force errors, in both chemistry classes, and almost nothing for energy errors. Energy and force uncertainty are not interchangeable.
2. **MACE-MP-0's latent distance is not target-specific.** It adds a similar small amount beyond strain for all three targets.
3. **29% of MACE-MP-0's force errors are below 1 meV/Å** because symmetry fixes the forces at zero. Including them lowers every correlation, so results are given both ways.

### Not done
- **Relaxation failure:** only 240 materials have relaxations (E011); too few for a reliable classifier.
- **Transitions and dynamic instability:** need phonons or phase labels; none available here.
- **Full stress tensor:** only its trace (pressure) was analysed here; deviatoric errors are stored but their uncertainty was not studied.
- ORB-v3's negative correlation with pressure error is unexplained.


![](../../figures/figD_targets.png)
**Figure B1.** Energy, force and pressure errors on Alexandria (E016).


## B8. DFT reference (E017)


Status: **post hoc sensitivity**. Protocol `protocols/E017_reference_robustness.md`, committed before this version ran. Code `e017.py`, output `results/E017.json`.

### What was wrong in v9
v9 fitted per-element offsets to the difference of MACE's *errors* against the two references. Because the references use different geometries, that difference contains MACE's own response. Fitted that way, the lanthanide conclusion depended on the estimator: +0.25 with Huber, +0.03 with least squares.

Here offsets are fitted to the DFT labels alone. No model output enters.

### Result: change in u_lat ranking from 25 to 150 GPa

| | Alexandria labels | MatPES, raw | Huber (primary) | Least squares | LAD | Huber ε = 3 | Huber at 25 GPa only |
|---|---|---|---|---|---|---|---|
| N, fit E005 → test E010 | −0.02 [−0.10, 0.05] | +0.25 | **−0.04 [−0.12, 0.03]** | −0.08 [−0.16, −0.01] | −0.04 | −0.08 | −0.06 |
| N, fit E010 → test E005 | +0.04 [−0.03, 0.12] | +0.35 | **0.00 [−0.08, 0.07]** | −0.06 [−0.13, 0.02] | 0.00 | −0.07 | −0.02 |
| L, fit E005 → test E010 | +0.33 [0.26, 0.39] | +0.31 | **+0.27 [0.22, 0.32]** | +0.28 [0.22, 0.33] | +0.27 | +0.28 | +0.28 |
| L, fit E010 → test E005 | +0.32 [0.25, 0.39] | +0.30 | **+0.32 [0.26, 0.38]** | +0.32 [0.26, 0.38] | +0.32 | +0.32 | +0.33 |

### Findings
1. **The lanthanide rise does not depend on the estimator** once the model is out of the fit. This replaces the v9 caveat.
2. **The non-lanthanide rise under raw MatPES labels is an offset artefact** under every estimator.
3. **The offsets generalise.** Median residual on unseen chemical systems (Huber): non-lanthanide 5 → 12 meV/atom from 25 to 150 GPa, against a raw spread of 39 → 45; lanthanide 25 → 90–97, against 460–490 → 700–710.
4. **Reference uncertainty for lanthanides remains large.** About 90 meV/atom at 150 GPa cannot be removed by element offsets, several times the energy differences that decide phase stability.
5. **Masking check:** the fitted offset correlates with MACE's Alexandria error at 0.04–0.16 for N and 0.06–0.25 for L. Small, but not zero for lanthanides at high pressure.

### Limits
Both references are PBE. Neither is ground truth for 4f electrons. A third reference (DFT+U, hybrid functional or all-electron) needs HPC access and is not available.


## B9. Data provenance


| Dataset | Source and licence | Used for | Overlap and caveats |
|---|---|---|---|
| Alexandria PBE high-pressure benchmark | Distributed with Loew et al., arXiv:2508.17792; CC BY 4.0 | Main evaluation (64,085 structures, 9,155 materials, 0–150 GPa) | 1–6 atoms per cell; DFT-relaxed. Generated by the same project as part of the ORB-v3 and MatterSim training data |
| WBM-MatPES high-pressure sets | De Breuck et al., arXiv:2610.14891 | Second DFT reference (38,219 structures, 25–150 GPa) | **Same materials** as Alexandria, so it tests the reference and not new chemistry |
| OpenCSP | arXiv:2509.10293; AIS Square dataset 369; CC BY 4.0 | External validation (E014) | Selected chemical systems absent from both MPtrj and Alexandria-HP. Archive holds 1,195,867 structures; the paper states 1,522,206. Unexplained |
| MPtrj | Deng et al., arXiv:2302.14231 | 5,000 reference frames for the latent distance; list of training chemical systems | Training set of every added model |
| OMat24 | arXiv:2410.12771 | ORB compression-novelty reference (v9 only) | – |

**OpenCSP file:** `opencsp.tar`, 1,161,994,240 bytes, SHA256 `d27a8916ed56042c013670a73de314a5027f3725700cebdbb86ea6ed80845a92`. Not redistributed here; download it from the source.

**OpenCSP DFT settings (from the paper):** ABACUS plane waves, PBE, norm-conserving pseudopotentials, 1360 eV cutoff, no spin polarisation, no Hubbard U. This differs from the models' training reference, so energy errors need per-element alignment.

**OpenCSP selection (E014).** 886,064 structures in 89,843 chemical systems were eligible after excluding 19,084 structures from other sources and every chemical system in MPtrj (25,021 shared) or Alexandria-HP (4,049 shared). One structure per chemical system was drawn: 2,500 offset, 2,000 development, 5,000 test. The manifest with identifiers and labels is `EXPERIMENT_RESULTS/E014_manifest.csv`.

**Splits.** Alexandria is split 40/20/40 by chemical system. No system is shared between splits (recomputed in the audit).

**Label blindness.** Scoring scripts read files that contain geometry only. Labels were joined in analysis scripts committed beforehand.


## B10. Model provenance


| Model | Checkpoint | SHA256 (first 16) | Package | Training data | Precision |
|---|---|---|---|---|---|
| MACE-MP-0 medium | `20231203mace128L1_epoch199model` | 01bfe22100139f42 | mace-torch 0.3.12 | MPtrj | float64 (v9); float32 (E013, E014, E018) |
| MACE-MP-0 small | `2023-12-10-mace-128-L0_energy_epoch-249.model` | 2ddb079cee0e131e | mace-torch 0.3.12 | MPtrj | float32 |
| MACE-MP-0 large | `MACE_MPtrj_2022.9.model` | f80e992b65ab8f88 | mace-torch 0.3.12 | MPtrj | float32 |
| CHGNet | 0.3.0 | packaged with chgnet 0.3.8 | chgnet 0.3.8 | MPtrj | float32 |
| ORB-v3 conservative-inf-omat | `orb_v3_conservative_inf_omat` | not recorded | orb-models 0.7.0 | OMat24 | float32-highest |
| MatterSim v1 5M | `MatterSim-v1.0.0-5M.pth` | not recorded | mattersim 1.2.5 / 1.2.3 | MPtrj, Alexandria, proprietary | accuracy reference only |

- **Check of the new scorer:** on 10 calibration structures, float32 medium predictions match the stored float64 values to about 1e-6 eV/atom.
- **Latent reference:** each model has its own descriptors for the same 5,000 MPtrj frames (seed 20261216), k = 5, same element.
- **Ensemble:** small, medium and large differ in size and training run, not only in random seed. It is not a matched deep ensemble.
- **Shared training data:** every model added in the extension was trained on MPtrj. ORB-v3 is the only scored model trained on other data. It was not run on OpenCSP, because that needs a GPU session.


## B11. Reproduction


**Hardware used:** Intel Mac, CPU only, 8 GB RAM. ORB-v3 and MatterSim ran on free Kaggle GPUs (v9 work).
**Main environment:** Python 3.11; torch 2.2.2, mace-torch 0.3.12, e3nn 0.4.4, ase 3.30.0, numpy 1.26.4, scipy 1.17.1, scikit-learn 1.9.1, pandas 3.0.6, matplotlib 3.11.2.
**CHGNet environment:** chgnet 0.3.8, torch 2.2.2, numpy 1.26.4, pymatgen 2026.10.24, scikit-learn 1.9.1.
**Document builder:** python-docx, markdown, beautifulsoup4 and Google Chrome.

v9 analyses: see `REPRODUCE.md` in the repository. Extension, from the repository root with `PYTHONPATH=.`:

| Step | Command | Output |
|---|---|---|
| Audit recompute | `python research/ext/audit/independent_recompute.py` | `audit/independent_recompute.json` |
| OpenCSP index and sample | `python research/ext/ocsp_index.py`; `python research/ext/e014_sets.py` | `results/E014_manifest.csv`, `E014_population.json` |
| Label-free inputs | `python research/ext/make_sets.py` | `sets/*.pkl` |
| Scoring (CPU hours, resumable) | `bash research/ext/run_e013.sh`; `bash research/ext/run_e014.sh` | `scores/` |
| E013 | `python -m research.ext.e013_analyse`; `python -m research.ext.e013_posthoc` | `results/E013*.json` |
| E014, E018 | `python -m research.ext.e014_analyse e014`, then `e018` | `results/E014.json`, `E018.json` |
| E015, E016, E017 | `python -m research.ext.e015_e016`; `python -m research.ext.e017` | `results/E015_E016.json`, `E017.json` |
| Independent check of E014, E018 | `python research/ext/audit/check_e014_e018.py` | `audit/check_e014_e018.json` |
| Figures | `python research/ext/make_figures.py` | `figures/` |
| Documents | `python research/ext/build_docs.py SRC.md OUT` | DOCX, PDF |

### What cannot be reproduced from the public release today
- Per-structure predictions (`results/singlepoints`, 253 MB; `results/latent_kaggle`, 280 MB; `research/ext/scores`, 483 MB) are git-ignored. **They must be deposited, for example on Zenodo.** Otherwise they have to be regenerated, with a GPU for ORB-v3 and MatterSim.
- The extension branch `research-extension` has not been pushed.
- A rerun in a clean environment has not been done.


## B12. Experiment registry


Generated from `research/EXPERIMENT_REGISTRY.csv`. Negative and withdrawn results are kept.

| ID | Hypothesis | Status label | Data | Result | Output |
|---|---|---|---|---|---|
| E001 | H0/H6 | exploratory | Alexandria-HP v6 splits (cal→test) | Chemistry lookup B ≥ u_lat at 7/7 pressures (MACE); prior+u adds +0.01–0.02 AUROC; ORB prior AUROC 0.64–0.92 vs head ~0.5 | research/results/E001_chemprior.json |
| E002 | R2 confound | exploratory | test split | Within-pressure permutation: MACE gain structure-specific (p=0.001); ORB 75% pressure tracking, residual p=0.019 | research/results/E002_nc1b.json |
| E003 | H7 | exploratory | test split | Deviation from other models: MACE B 0.63–0.97 (≥25 GPa); ORB 0.42–0.86; single judges: MatterSim near-oracle at 0 GPa (B 0.73/0.94, likely Alexandria training overlap); MACE-as-judge for ORB 0.35–0.75; own UQ 0.19–0.49 / ~0 | research/results/E003_hetero_ensemble.json |
| E005 | H8 | exploratory | WBM-MatPES pressure sets ∩ v6 test chemsys | 18,980 test-chemsys structures; WBM split counts cal 19,239 / val 9,573 / test 18,980 | research/results/wbm/ |
| E004 | H2 | pre-registered exploratory (tag protocol-v7-E004) | cal P≤100 fit; val P≤100 conformal; test 125–150 eval | MACE dev_feat: unseen cov 0.921 [0.911,0.931], IS 3808 vs nearest-bin 9010, lin_P 10170 → H2 SUPPORTED. ORB dev: cov 0.825 [0.814,0.837] <0.85, IS 461 vs 471/498 → PARTIAL | research/results/E004_extrap_{dev,final}.json |
| E006 | H1 | exploratory | test split | No monotone decline of AUROC with δ-tercile within pressure (MACE 0.63/0.59/0.65) → H1 not supported by this measure; u adds +0.014 [0.006,0.023] AUROC over chem prior (MACE); ORB head subtracts −0.078 | research/results/E006_shift_strata.json |
| E007 | conformal validity | exploratory (procedure audit) | cal/val/test | Same score selected on calibration as on validation; 100% bootstrap stability; cross-fitted Mondrian coverage 0.88–0.91 (MACE), 0.88–0.93 (ORB) → selection/quantile reuse immaterial | research/results/E007_selection_audit.json |
| E008 | H8 (architecture vs data) | DRAFT protocol, not run | test (planned) | Feasible on CPU (~0.07–0.16 s/structure, 554 MB); same MPtrj training data as MACE; no native UQ; protocol draft only | research/chgnet/FEASIBILITY_REPORT.md |
| E001b | H0 | exploratory | test | Paired: prior − u_lat B = +0.078 [0.055,0.099]; prior − V_seed +0.168 [0.142,0.191]; prior − C +0.015 [−0.007,0.037] | manuscript_v7 §5.3 |
| E009 | — | exploratory (audit) | Alexandria cal+test without lanthanide-containing structures | post-hoc subgroup: u_lat meets blindness rule without lanthanides (test −0.081 [−0.148, −0.005]); research/audit/v7_lanthanide_subset.json |  |
| E010 | H8 (subgroup) | prospective hypothesis-informed replication (user alias E007); NOT confirmatory | WBM-MatPES ∩ v6 calibration chemsys (19,239; manifest research/e010/manifest.csv) | complete: 19,239, 0 failures; H1-N rise +0.25 [0.18,0.33] (C2 weakened); H1-L rise +0.31; H3 inconclusive; H2-N lookup better +0.27; H2-L u better −0.17 (reference-confounded); research/E007_RESULTS.md |  |
| E011 | Strain from MACE-MP-0 relaxations ranks errors better than u_lat (per chemistry class) | pre-registered exploratory | Alexandria test split, 240 materials (120 N, 120 L) | N: model strain better G=+0.23 [0.06,0.39]; L: u better G=-0.17 [-0.31,-0.04] | research/results/E011_model_strain.json |
| E012 | Post-review robustness checks | exploratory (post hoc) | Alexandria test; E005/E010 | u beyond strain +0.045 to +0.069 (boosted); tail recall 0.96 [0.92,0.99]; lanthanide reference disagreement structure-specific | research/results/STEP4_nonlinear.json; tail_robustness.json; reference_offset_alignment.json |
| E013 | Strain beats uncertainty for other MPtrj models and an ensemble | pre-registered exploratory | Alexandria test split, 21,840 compressed structures | Strain beats latent distance (CHGNet N,L; small N; small L inconclusive); ensemble spread beats strain (N -0.046, L -0.043). Deviation: lane B restarted for a missing package | research/ext/results/E013.json |
| E014 | Seven statements transfer to unseen chemical systems | pre-registered confirmatory | OpenCSP, 5,000 test structures | V1, V2, V5, V7 CONTRADICTED; V3, V4 supported; V6 inconclusive and uninformative (tie artefact) | research/ext/results/E014.json |
| E014-PH | Why E014 contradicted earlier results | post hoc | OpenCSP; Alexandria | 25% noble-gas structures drive latent distance; without them u 0.14, strain 0.10, ensemble 0.31. First run of posthoc2 crashed before output (wrong field name), fixed and rerun | research/ext/results/E014_posthoc*.json |
| E015 | Signals save DFT calculations at a fixed budget | exploratory | Alexandria test split | No useful saving at 25 meV/atom; savings only for severe errors; do not transfer to OpenCSP | research/ext/results/E015_E016.json |
| E016 | Signals rank force and pressure errors | exploratory | Alexandria test split | ORB-v3 head +0.33 beyond strain for forces, ~0 for energy | research/ext/results/E015_E016.json |
| E017 | Pressure trends survive model-free reference alignment | post hoc | E005 and E010 materials | Lanthanide rise robust to five estimators; non-lanthanide rise is an offset artefact | research/ext/results/E017.json |
| E018 | Latent distance is the better warning for lanthanides when strain comes from the model | pre-registered, informed by E011 | Alexandria test split, 3,193 materials | NOT supported: strain better in N (+0.21) and L (+0.10). v9 lanthanide claim withdrawn | research/ext/results/E018.json |



# Part C. Supplementary Information of version 9



This document contains the information needed to reproduce and independently inspect the analyses of the main text. Analysis categories follow main-text Table 3: confirmatory (protocol v6), pre-registered gate (post-freeze amendment), secondary (pre-listed in v6), pre-registered after exploration (protocol v7-E004), pre-registered hypothesis-informed replication (protocol E007, registry E010) and exploratory. Every number traces to a result file in `results/` or `research/results/` and to a line in the experiment registry `research/EXPERIMENT_REGISTRY.csv`.


# S1. Complete dataset statistics

**Table S1.** Splits (chemical-system-disjoint; 40/20/40 at random over chemical systems).

| | Calibration | Validation | Test | Total |
|---|---|---|---|---|
| Chemical systems | 3,193 | 1,596 | 3,193 | 7,982 |
| Materials | 3,687 | 1,828 | 3,640 | 9,155 |
| Structures | 25,809 | 12,796 | 25,480 | 64,085 |
| Structures per pressure | 3,687 | 1,828 | 3,640 | 9,155 |

**Table S2.** Composition and size.

| Quantity | Value |
|---|---|
| Elements present | 85 (up to Z = 94) |
| Materials by number of elements | 1: 19; 2: 1,028; 3: 5,743; 4: 2,359; 5: 5; 6: 1 |
| Atoms per cell | 1–6 (median 5) |
| Pressures | 0, 25, 50, 75, 100, 125, 150 GPa (every material at every pressure) |
| Topology-preserving subset E1 | 71% of structures at 25 GPa, 47% at 150 GPa |
| Structures with δ<sub>max</sub> > 0 (MPtrj reference) | 31% at 0 GPa; essentially all above 50 GPa |
| Failure prevalence (\|ΔE\| > 25 meV/atom), test | MACE-MP-0 34% (0 GPa) → 96% (150 GPa); ORB-v3 64–93% |

![](../../../../paper/figures/fig5_signals.png)
**Figure S1.** (a) Compression novelty δ<sub>max</sub> relative to MPtrj (median and 10–90% range). (b) Fraction of structures keeping their 0 GPa topology (subset E1). Calibration split.

**Second reference (WBM-MatPES).** For the test-split chemical systems, 18,980 WBM-MatPES structures at 25–150 GPa were evaluated with MACE-MP-0 (main-text Section 4.7).

# S2. Model configurations and versions

**Table S3.** Models, versions and checkpoints (as logged in `registry/runs.jsonl`).

| Model | Package / version | Checkpoint | Precision | Hardware |
|---|---|---|---|---|
| MACE-MP-0 medium | mace-torch 0.3.12 | `20231203mace128L1_epoch199model` (SHA-256 prefix 01bfe22100139f42) | float64 | laptop CPU and Kaggle T4 |
| ORB-v3 conservative-inf-omat | orb-models v0.7.0 | `orb_v3_conservative_inf_omat` | float32-highest | Kaggle T4 |
| MatterSim v1 5M | mattersim 1.2.5 (calibration), 1.2.3 (test) | `MatterSim-v1.0.0-5M.pth` | float32 | Kaggle T4 |
| CHGNet (feasibility only) | chgnet 0.3.8 | `0.3.0` (412,525 parameters) | float32 | laptop CPU |

Uncertainty components: MACE latent reference of 5,000 MPtrj frames (*k* = 5); five MLP heads on mean-pooled descriptors for *V*<sub>seed</sub>; δ references of 200,000 frames of MPtrj (MACE-MP-0, MatterSim proxy) and of the OMat24 AIMD validation subsets (ORB-v3).

**CHGNet feasibility.** CHGNet runs on the available CPU at 0.07–0.16 s per structure (median, while another job occupied the CPU) with a peak memory of 554 MB, so the full test split would take about an hour. It predicts energy, forces, stress and magnetic moments, and exposes atom features for a latent-distance score, but has no native uncertainty, and was trained without dropout (so MC dropout is not valid). It is trained on MPtrj, the same data as MACE-MP-0, so it would add architectural but not training-data diversity. It was not evaluated; a draft protocol is in S5.

# S3. Data preprocessing details

- **Energy.** Benchmark files store enthalpy *H*; energy *E* = *H* − *PV* with *P* the target pressure and *V* the cell volume (1 eV/Å<sup>3</sup> = 160.218 GPa).
- **Stress.** VASP stresses were converted to the tension-positive convention; a unit test checks that −tr σ/3 recovers the target pressure.
- **Topology subset E1.** A structure at *P* > 0 belongs to E1 if pymatgen's StructureMatcher (ltol 0.2, stol 0.3, angle tolerance 5°, scaled) matches it to its own 0 GPa structure and its CrystalNN coordination multiset is unchanged.
- **Secondary label.** Training data and benchmark use different DFT settings, which shift errors by an element-dependent constant. A secondary label subtracts per-element offsets fitted by least squares on calibration data at 0 GPa only. Verdicts use the primary label.
- **Missing values.** 1.6% of structures contain an element absent from the MACE latent reference; they receive *u*<sub>lat</sub> = ∞ (ranked as most uncertain) and are retained. In isotonic calibration, non-finite scores take the calibration median. No structure was excluded for any model.
- **Second reference.** WBM-MatPES entries were assigned to splits by chemical system ("-".join(sorted elements)); only test-split systems were scored. Labels are *H*<sub>pred</sub> − *H*<sub>DFT</sub> per atom at the MatPES-relaxed geometry; at fixed geometry and pressure this equals the energy error.

# S4. Mathematical definitions

Let *e*<sub>s</sub> = |ΔE<sub>s</sub>| be the absolute energy error per atom of structure *s*, *P*(*s*) its pressure and *g*(*s*) its chemical system.

- **Latent distance.** *u*<sub>i</sub> = (1/*k*) Σ<sub>n=1..k</sub> ‖*h*<sub>i</sub> − *h*<sub>(n)</sub>‖, the mean distance from atom *i*'s MACE invariant descriptor *h*<sub>i</sub> to its *k* = 5 nearest same-element reference descriptors; *u*<sub>lat</sub>(*s*) = max<sub>i∈s</sub> *u*<sub>i</sub>.
- **Head variance.** *V*<sub>seed</sub>(*s*) = Var<sub>h=1..5</sub>[*f*<sub>h</sub>(*h̄*<sub>s</sub>)], with *f*<sub>h</sub> MLP heads (different seeds) on the mean-pooled descriptor *h̄*<sub>s</sub>.
- **ORB confidence.** *u*<sub>conf</sub>(*s*) = max<sub>i</sub> (or mean<sub>i</sub>) Σ<sub>b</sub> *p*<sub>ib</sub> *c*<sub>b</sub>, the expected bin centre of atom *i*'s 50-bin force-error classifier over 0–0.3 eV/Å.
- **Compression novelty.** δ<sub>i</sub> = max<sub>j: d<sub>ij</sub><6 Å</sub> max(0, 1 − *d*<sub>ij</sub>/*q*<sub>ab</sub>), *q*<sub>ab</sub> the 1st percentile of pair distances in the reference (fallback 0.9 × sum of covalent radii when fewer than 50 samples); δ<sub>max</sub>(*s*) = max<sub>i</sub> δ<sub>i</sub>.
- **Detector.** *C* = σ(β<sub>0</sub> + β<sub>1</sub>*z*<sub>u</sub> + β<sub>2</sub>*z*<sub>δ</sub> + β<sub>3</sub>*z*<sub>u</sub>*z*<sub>δ</sub>), *z*<sub>u</sub> = *z*(log *u*), *z*<sub>δ</sub> = *z*(δ<sub>max</sub>), standardised and fitted on calibration (frozen in `freeze.json`).
- **Chemistry × pressure lookup.** *L*(*z*, *P*) = mean{*e*<sub>s'</sub> : *s'* ∈ calibration, *P*(*s'*) = *P*, *z* ∈ *s'*}; score(*s*) = mean over distinct elements *z* of *s* of *L*(*z*, *P*(*s*)), with the pressure mean for unseen (*z*, *P*).
- **Cross-model deviation.** *D*<sub>m</sub>(*s*) = |ε<sub>m</sub>(*s*) − (1/2) Σ<sub>j≠m</sub> ε<sub>j</sub>(*s*)|, ε the predicted energy per atom; *D*<sub>m|j</sub>(*s*) = |ε<sub>m</sub>(*s*) − ε<sub>j</sub>(*s*)| = |ΔE<sub>m</sub>(*s*) − ΔE<sub>j</sub>(*s*)|.
- **Blindness index.** *B*(*P*) = Spearman(*u*, *e*) over structures with pressure *P*.
- **Shared fraction (R1).** *S*<sub>b</sub> = Var(*c*)/mean<sub>m</sub>Var(*r*<sub>m</sub>), *c* = (*r*<sub>1</sub> + *r*<sub>2</sub>)/2 for signed errors *r*. For correlation ρ and variance ratio *r*, *S*<sub>b</sub> = (1 + *r* + 2ρ√*r*)/(2(1 + *r*)) → 1/2 as *r* → ∞. Scale-free version *S*<sub>z</sub> on per-model, per-pressure standardised errors equals (1 + ρ)/2.
- **Normalised split conformal.** Nonconformity *R*<sub>s</sub> = *e*<sub>s</sub>/*s*(*x*<sub>s</sub>); for *n* validation scores, *q* = the ⌈(*n* + 1)(1 − α)⌉-th smallest *R*; interval [0, *q s*(*x*)]. Group-weighted: weights 1/|*g*| per structure. Group-level: *R*<sub>g</sub> = max<sub>s∈g</sub> *R*<sub>s</sub>, quantile over groups. Mondrian: separate *q* per pressure.
- **Interval score.** IS(*w*, *e*) = *w* + (1/α) max(0, *e* − *w*), α = 0.1.
- **Transfer scales.** log *s*(*x*) = *a* + **b**ᵀ*x* fitted by least squares on log(*e* + 10<sup>−4</sup>) over calibration structures with *P* ≤ *P*<sub>fit</sub>, with *x* = *P* (pressure-linear); (log *u*, δ, *P*); (log *u*, δ); log(*D* + 10<sup>−3</sup>); or (log(*D* + 10<sup>−3</sup>), log *u*, δ), where *D* is the deviation from the other scored model.

# S5. Complete experimental protocols

**Protocol v6 (confirmatory; git tag `protocol-v6`).** Hypotheses and criteria fixed before test data were seen:
- *Blindness:* a (model, score) pair is blind if the Spearman correlation of *B*(*P*) with *P* is negative and the 95% interval of *B*(150) − *B*(0) lies below zero; blindness is established if at least one model is blind on both E2 and E1 (evaluated on calibration).
- *R1:* the shared fraction *S*<sub>b</sub> rises with pressure for models trained on disjoint data.
- *R2:* ΔAUROC = AUROC(*C*) − AUROC(baseline) > 0 on test, 95% paired grouped bootstrap (2,000), Holm across models; safeguards: within-pressure AUROC and NC1 permutation; robustness grid S5 (108 settings, ≥ 80% agreement).
- Baseline selection on validation, then baseline and *C* frozen with a cryptographic fingerprint (tag `baseline-freeze`) before the test split was opened.

## S5.1 Protocol v7-E004 (pre-registered exploratory; tag `protocol-v7-E004`)


Written 2026-12-17 after the development run (`research/results/E004_extrap_dev.json`, validation only) and BEFORE any test-split evaluation of E004. Committed and tagged `protocol-v7-E004` before `python -m pbu.e004_extrap final` is run.

#### Question
Can a normalised split-conformal interval for |ΔE|, calibrated only on structures at P ≤ 100 GPa, keep 90% coverage at the unseen pressures 125 and 150 GPa?

#### Frozen procedure (code: pbu/e004_extrap.py at the tagged commit)
- Scale s(x) fitted on the calibration split at P ≤ 100 GPa (OLS on log|ΔE|).
- Conformal quantile on the validation split at P ≤ 100 GPa (structure-level, α = 0.10).
- Evaluation on the test split at 125 and 150 GPa ("unseen"); 0–100 GPa reported for reference.

#### Method selection (fixed from the development run, by a rule stated here)
Rule: per model, the scale with the lowest unseen interval score in development among those with development unseen coverage ≥ 0.80.
- MACE-MP-0 → `dev_feat` (dev: coverage 0.881, IS 4,098 meV/atom).
- ORB-v3 → `dev` (dev: coverage 0.838, IS 466 meV/atom).

Comparators (all reported): `const`, `iso_u` (revision-2 pooled method), `nearest_bin` (Mondrian at 100 GPa applied to unseen pressures), `lin_P`.

#### Success criteria for H2 (per model, test, unseen pressures pooled)
1. Coverage of the selected method ≥ 0.85; and
2. Its mean interval score is lower than both `nearest_bin` and `lin_P`.

H2 is supported for a model only if both hold; partially supported if only one holds; otherwise not supported. Results are reported whatever they are.

#### Known caveats (stated before the result)
- Development used P_fit = 75 GPa; the final uses 100 GPa, so the extrapolation distance differs (25–50 vs 25–75 GPa).
- `dev` uses the other scored model's prediction (MACE ↔ ORB), so the method needs two models; the judge models were trained on partly Alexandria-derived data (ORB-v3), which may help.
- The test split has been used for other exploratory analyses; E004 itself has never been evaluated on it.


**Development results (validation, calibration ≤ 75 GPa, evaluation at 100–150 GPa).** Table S4 lists all candidate scales; the selection rule picked `dev_feat` for MACE-MP-0 and `dev` for ORB-v3.

**Table S4.** Development run of the transfer test (validation split; not test).

| Scale | MACE-MP-0 coverage | MACE-MP-0 IS (meV/atom) | ORB-v3 coverage | ORB-v3 IS (meV/atom) |
|---|---|---|---|---|
| constant | 0.426 | 10,084 | 0.538 | 705 |
| own uncertainty (isotonic) | 0.674 | 8,324 | 0.607 | 634 |
| nearest pressure | 0.732 | 7,966 | 0.738 | 542 |
| pressure-linear | 0.905 | 7,637 | 0.499 | 747 |
| log *u*, δ, *P* | 0.839 | 7,205 | 0.504 | 742 |
| log *u*, δ | 0.653 | 8,251 | 0.520 | 725 |
| deviation | 0.588 | 6,461 | **0.838** | **466** |
| deviation + log *u* + δ | **0.881** | **4,098** | 0.737 | 500 |

## S5.2 Draft protocol E008 (CHGNet; not frozen, not run)

Status: DRAFT (not frozen, not run). Freeze = commit + tag `protocol-v7-E008` before any test-split CHGNet output is computed.

**Research question.** Holding training data fixed (MPtrj), does a second architecture (CHGNet) show the same pressure behaviour of latent-distance uncertainty as MACE-MP-0, and does cross-model deviation lose its power when the judge shares the training data?

**Hypotheses.**
- H8a (architecture-independence): within-pressure B(P) of CHGNet's latent distance rises with pressure as for MACE (B(150) − B(0) > 0) and does not exceed the E001 chemistry prior.
- H8b (judge independence): for MACE errors, deviation from CHGNet (same data) ranks errors worse than deviation from ORB-v3 (different data), at every pressure ≥ 50 GPa.

**Dataset / split.** Alexandria-HP v6 test split (25,480 structures; CHGNet never evaluated on it; no tuning on it) and WBM-MatPES test chemsys (external reference). Calibration split only for the chemistry prior and any scale fitting.

**Uncertainty methodology (fixed in advance).** u_lat^CHGNet = max over atoms of the mean Euclidean distance to k = 5 same-element nearest neighbours among CHGNet atom features (64-d) of the same 5,000 MPtrj frames used for MACE (seed 20261216). No hyperparameter tuning. MC dropout excluded (invalid).

**Baselines.** Chemistry prior (E001); MACE u_lat; random; cross-model deviation from each other model.

**Statistics.** Within-pressure Spearman and AUROC (F-abs, 25 meV/atom); grouped bootstrap over chemical systems (2,000); paired differences for H8b; Holm across the 5 pressures ≥ 50 GPa for H8b.

**Success / failure.** H8a supported if the B(150) − B(0) CI > 0; "uncertainty adds beyond chemistry" only if rank-average(prior, u) − prior CI > 0. H8b supported if the paired difference CI < 0 at ≥ 4 of 5 pressures after Holm. Otherwise not supported; reported regardless.

**Limitations.** Same training data as MACE (by design); float32; no native uncertainty; MPtrj–Alexandria overlap unquantified; test split previously used for other analyses (not for CHGNet).


# S6. Additional pressure-wise results

## S6.1 Forces, stress and error decomposition (exploratory)


**The ORB-v3 head works on its own target.** Recomputing the blindness index with force error as the target changes the verdict for ORB-v3 (Fig. S2a):
- its confidence head ranks force RMSE well (*B* = 0.55–0.59) at every pressure, with no decline (*B*(150) − *B*(0) = +0.02 [−0.02, +0.05]);
- it is silent about energy error;
- for pressure error, it becomes *negatively* correlated under compression (*B* from 0.17 to −0.22, difference −0.39 [−0.44, −0.34]).

This drift formally meets the blindness criterion for a target the head was never trained on.

For MACE-MP-0, both scores also rank force and pressure errors better at high pressure:
- *u*<sub>lat</sub> versus force RMSE rises from 0.14 to 0.28;
- *V*<sub>seed</sub> versus |ΔP| rises from 0.02 to 0.43.

**Error decomposition (exploratory; Table S5).** Each signed test error is split into three additive parts:
- a pressure bias (the mean error at each pressure);
- a material offset (each material's mean error over its seven pressures, after removing the bias);
- a residual (the pressure- and structure-specific remainder).

The parts differ sharply between models.
- **MACE-MP-0:** 70% of the error variance is residual, 27% material offset and 3% pressure bias.
- **ORB-v3:** 57% material offset, 27% pressure bias and 16% residual.
- **MatterSim:** 62% material offset and 37% residual.

Within each pressure, MACE-MP-0's scores correlate mainly with the *signed* material offset: Spearman 0.25 [0.22, 0.28] for *u*<sub>lat</sub>, 0.33 [0.30, 0.36] for *V*<sub>seed</sub> and 0.24 [0.21, 0.27] for δ. They correlate only weakly with the magnitude of the residual (0.01–0.16). They therefore flag materials that MACE-MP-0 makes too high in energy at every pressure, rather than the pressure at which a given material fails.

ORB-v3's head correlates with no component (|ρ| ≤ 0.07). δ correlates weakly and negatively with ORB-v3's signed residual (−0.13 [−0.14, −0.12]): structures with more novel contacts are predicted slightly too soft, the same direction as ORB-v3's pressure bias.

**Table S5.** Error decomposition on the test split (exploratory). Left: share of error variance. Right: within-pressure Spearman correlation of each score with each component, averaged over pressures.

| Model | Score | Bias share | Offset share | Residual share | ρ(score, signed offset) | ρ(score, \|residual\|) |
|---|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | 0.03 | 0.27 | 0.70 | 0.25 [0.22, 0.28] | 0.16 [0.13, 0.18] |
| MACE-MP-0 | *V*<sub>seed</sub> | | | | 0.33 [0.30, 0.36] | 0.11 [0.08, 0.14] |
| MACE-MP-0 | δ | | | | 0.24 [0.21, 0.27] | 0.01 [−0.02, 0.03] |
| ORB-v3 | *u*<sub>conf</sub> (mean) | 0.27 | 0.57 | 0.16 | 0.00 [−0.03, 0.03] | 0.06 [0.04, 0.09] |
| ORB-v3 | δ | | | | −0.03 [−0.05, 0.01] | 0.10 [0.08, 0.12] |
| MatterSim v1 | – | 0.01 | 0.62 | 0.37 | – | – |

**What δ measures.** δ alone discriminates within pressure bins for MACE-MP-0 (AUROC 0.57–0.72, rising with pressure) but not for ORB-v3 (0.47–0.54).

It transfers to a third architecture without any fitting. For MatterSim, using MPtrj distances as a proxy reference, δ alone reaches a within-pressure AUROC of 0.58–0.64 (Fig. S2b). This is a label-free check on one model, not the planned transfer test R4.

The contrast suggests a mechanism: δ helps where the training data lack short contacts (MPtrj), and helps less for ORB-v3, whose OMat24 training frames include rattled and high-temperature configurations with short contacts.

![](../../../../paper/figures/fig11_physics.png)
**Figure S2.** Physical interpretation on the test split (exploratory). (a) Spearman correlation of ORB-v3's confidence head with three error targets within each pressure bin. (b) Within-pressure AUROC of δ alone for F-abs for each model.



## S6.2 Imbalance-aware detection and DFT selection (exploratory)


Suppose a user recomputes with DFT the structures each score flags as most uncertain, separately at each pressure. The risk–coverage curves (Fig. S3) show how much that helps.

For MACE-MP-0, uncertainty is useful: recomputing the 30% most uncertain structures lowers the mean error of those kept as follows.

| Ranking | Error of structures kept (meV/atom) |
|---|---|
| Random choice | 556 |
| *u*<sub>lat</sub> | 229 |
| *C* | 220 |
| Oracle (true error) | 134 |

The gap in favour of *C* widens at larger budgets: 83 versus 124 meV/atom when 90% of structures are recomputed.

For ORB-v3, its confidence head is no better than random choice, while δ alone gives a modest reduction (78 versus 102 meV/atom at 90%).

Measured as DFT calls saved, the improvement from δ is small:
- to recover 80% of F-abs failures, *C* needs 74.9% of structures recomputed, against 75.4% for *u*<sub>lat</sub> and 80% at random;
- this difference of −0.5 percentage points [−0.8, −0.3] is statistically clear but practically minor;
- the main reason is that failures are the majority at high pressure, which bounds what any ranking can save.

**Class imbalance (exploratory; Table S6).** Because failures become the majority class, AUROC and PR-AUC for failures say little at high pressure. Failure prevalence rises from 34% to 96% for MACE-MP-0 and lies between 64% and 93% for ORB-v3. The average precision for failures (0.98 for MACE-MP-0 at 150 GPa) barely exceeds the prevalence. We therefore also report:
- **PR-AUC for the minority class**, i.e. finding the structures that are *reliable*, ranked by low uncertainty;
- **balanced accuracy** at an operating point fixed on the calibration split (the per-pressure threshold giving 80% failure recall there), then applied unchanged to test;
- **catastrophic errors**, |ΔE| > 250 and > 500 meV/atom, as a separate detection task.

The results separate the two models clearly:
- **MACE-MP-0.** Low uncertainty finds reliable structures at 2.5–3.0 times the chance rate at 150 GPa (average precision 0.10–0.13 against a prevalence of 0.04). *C* improves on the baseline at 100 GPa (+0.045 [+0.026, +0.064]) and, more weakly, at 150 GPa (+0.022 [+0.006, +0.040]). Balanced accuracy is modest (0.55–0.67 across pressures); at 100–150 GPa, specificity at 80% recall is only 0.38–0.55. Catastrophic errors are ranked well: average precision for |ΔE| > 500 meV/atom is 0.54 at 100 GPa against a prevalence of 0.27, and 0.70–0.72 at 150 GPa against 0.52.
- **ORB-v3.** Every score is at chance on every metric: balanced accuracy 0.48–0.53, and minority-class average precision equal to the success rate.

The DFT savings are bounded by the prevalence. When 96% of structures fail, even a perfect ranking must recompute 77% of them to catch 80% of failures; the scores need 78–79% [78, 79]. The savings are real only at low and intermediate pressure: 61% [59, 64] of structures for MACE-MP-0 at 0 GPa, against 80% at random.

**Table S6.** Imbalance-aware detection within pressure bins (test split; exploratory). AP = average precision; brackets give 95% grouped-bootstrap intervals.

| Model | Score | *P* (GPa) | Failure prevalence | AP, reliable class (chance) | Balanced accuracy | AP, \|ΔE\| > 500 meV/atom (prevalence) |
|---|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | 100 | 0.91 | 0.15 [0.13, 0.19] (0.09) | 0.59 [0.56, 0.61] | 0.54 [0.50, 0.58] (0.27) |
| MACE-MP-0 | *C* | 100 | 0.91 | 0.20 [0.17, 0.24] (0.09) | 0.64 [0.61, 0.66] | 0.56 [0.52, 0.60] (0.27) |
| MACE-MP-0 | *u*<sub>lat</sub> | 150 | 0.96 | 0.10 [0.08, 0.13] (0.04) | 0.67 [0.63, 0.71] | 0.70 [0.67, 0.72] (0.52) |
| MACE-MP-0 | *C* | 150 | 0.96 | 0.13 [0.09, 0.16] (0.04) | 0.66 [0.62, 0.70] | 0.72 [0.70, 0.75] (0.52) |
| ORB-v3 | *u*<sub>conf</sub> | 150 | 0.93 | 0.08 [0.07, 0.09] (0.07) | 0.53 [0.50, 0.56] | 0.03 [0.02, 0.05] (0.02) |
| ORB-v3 | *C* | 150 | 0.93 | 0.08 [0.07, 0.10] (0.07) | 0.53 [0.50, 0.55] | 0.04 [0.02, 0.06] (0.02) |

The practical value of uncertainty at high pressure is therefore *triage by error magnitude*, not detection of a rare failure class.

![](../../../../paper/figures/fig10_risk_coverage.png)
**Figure S3.** Risk–coverage on the test split (exploratory): mean absolute error of the structures kept when the most uncertain structures in each pressure bin are recomputed with DFT, averaged over pressures. Oracle: ranking by the true error.



## S6.3 Phase-ranking case study (descriptive)


Polymorph pairs give a direct test of the decisions high-pressure users make. In total:
- 1,442 pair–pressure combinations come from 175 formulas, all three splits pooled;
- 789 remain after excluding pairs closer than 25 meV/atom (147 formulas).

The sample is too small to give a held-out test (protocol gate: at least 100 groups and 300 pairs per split), so the results are descriptive.

**Table S7.** Phase-ranking case study. Share of polymorph pairs whose stability order is predicted wrongly.

| Model | 0 GPa | 50 | 100 | 150 | AUROC of max(*u*<sub>A</sub>, *u*<sub>B</sub>) for a wrong ranking |
|---|---|---|---|---|---|
| MACE-MP-0 | 21% | 28% | 34% | 36% | 0.64 |
| ORB-v3 | 3% | 7% | 7% | 12% | 0.66 |
| MatterSim v1 | 9% | 9% | 7% | 11% | – |

Ranking errors rise with pressure for MACE-MP-0 and ORB-v3. MatterSim, which saw high-pressure data in training, stays at 6–11%.

The larger per-structure uncertainty of the two polymorphs flags wrong rankings modestly. δ does not flag them (AUROC 0.39–0.55). This is consistent with δ detecting *absolute* novelty, which largely cancels in the difference between two polymorphs at the same pressure.



# S7. Bootstrap and permutation details

**Table S8.** Resampling settings. All bootstraps resample chemical systems with replacement (all structures of a sampled system are included); intervals are percentile intervals.

| Analysis | Resamples | Seed | Statistic |
|---|---|---|---|
| Blindness gate, *B*(150) − *B*(0) | 2,000 | protocol v6 | difference of Spearman correlations |
| R2 ΔAUROC | 2,000, paired | protocol v6 | pooled AUROC difference, Holm across models |
| S5 robustness grid | same 2,000 resamples per setting | protocol v6 | ΔAUROC |
| Coverage intervals | 1,000 | 0 | coverage per pressure |
| Chemistry baseline (E001) | 300 | 3 | mean *B*, incremental AUROC |
| Paired lookup − uncertainty | 300 | 12 | difference of mean *B* |
| Rank-average increment (E006) | 300 | 6 | AUROC difference |
| Cross-model deviation (E003) | 300 | 4 | mean *B*, AUROC |
| Transfer test (E004) | 300 | 5 | coverage and interval score at unseen pressures |
| Selection audit (E007) | 200 | 7 | frequency of selected score |
| Second reference (E005) | 200 | 11 | mean *B* |

**Permutation tests.** NC1 (pre-registered) shuffles δ<sub>max</sub> within pressure × chemical-system groups; in the test split 89% of these groups are singletons and hold 78% of structures, so for most structures the permutation is the identity. The pressure-only permutation (exploratory) shuffles δ<sub>max</sub> within each pressure bin; both use frozen detector coefficients and 1,000 permutations, with *p* = (1 + #{permuted ≥ observed})/(1 + 1,000).

# S8. Additional calibration analyses

**Chemical-system-level rules (secondary/exploratory).**

**Dependence between structures.** Treating chemical systems rather than structures as the exchangeable unit does not change this picture.
- With per-pressure calibration, the group-weighted and group-level rules give 0.89–0.91 for *C* at every pressure for both models.
- The group-level rule pooled over pressures avoids under-coverage (0.95 at 150 GPa) only by over-covering elsewhere (0.97–0.99), with intervals almost twice as wide at 0 GPa (86 versus 47 meV/atom for MACE-MP-0). It protects whole chemical systems, not a given pressure.
- Coverage varies between chemical systems: with per-pressure calibration, 80–83% of systems with at least seven test structures reach a coverage of 0.8 or more.

The calibration error of *C* (ENCE 0.13–0.24 for MACE-MP-0) is at or below that of the baseline (0.18–0.29) at every pressure.



**ENCE.** The calibration error of *C* (ENCE 0.13–0.24 for MACE-MP-0) is at or below that of the baseline (0.18–0.29) at every pressure.

**Selection audit (exploratory).** Table S9 shows that the score chosen on validation is the one the calibration split chooses too, so the validation labels did not drive the choice.

**Table S9.** Baseline-score selection by AUROC (F-abs) on calibration and validation, and cross-fitted coverage on test.

| Model | Candidate | AUROC, calibration | AUROC, validation | Selected in bootstrap resamples | Cross-fitted Mondrian coverage (test, per pressure) |
|---|---|---|---|---|---|
| MACE-MP-0 | *u*<sub>lat</sub> | 0.824 | 0.820 | 100% | 0.884–0.908 |
| MACE-MP-0 | *V*<sub>seed</sub> | 0.761 | 0.750 | 0% | – |
| ORB-v3 | *u*<sub>conf</sub> (mean) | 0.576 | 0.591 | 100% | 0.885–0.931 |
| ORB-v3 | *u*<sub>conf</sub> (max) | 0.568 | 0.584 | 0% | – |

**Superseded analysis.**


An earlier version of Section 5.6 fitted the scale *s*(*u*) and took the conformal quantile on the same calibration split on which *C* had been fitted. This gives no finite-sample guarantee, and it was replaced by the three-split procedure of Section 4. The superseded numbers were nearly identical:
- pooled calibration at 150 GPa: 0.84 (baseline) and 0.85 (*C*) for MACE-MP-0, and 0.79 and 0.82 for ORB-v3;
- per-pressure calibration: 0.89–0.92 for both models.

They are kept in the result files (`calibration_test.json`) for transparency.



# S9. Robustness and sensitivity analyses


**δ settings (S5, secondary).** Table S10 summarises the 108-setting grid. The primary setting is a 1st-percentile contact distance, a 6 Å radius, 50 reference samples and a fallback factor of 0.9.

- **MACE-MP-0: robust.** ΔAUROC is positive and its 95% CI excludes zero in all 108 settings (ΔAUROC +0.006 to +0.012; the lowest CI bound is +0.0035). The gain shrinks slightly at the 5th percentile and at larger radii, but never changes sign.
- **ORB-v3: not robust.** The sign and significance hold in 72 of 108 settings (67%), below the pre-registered 80% bar. ΔAUROC ranges from −0.006 to +0.024. The failures depend on one parameter, the percentile defining the short-contact reference *q*<sub>ab</sub>. At the 0.5th and 1st percentiles every setting agrees with the primary result; at the 2nd percentile the 7 Å radius cells fail; at the 5th percentile no setting retains a gain (ΔAUROC −0.006 to 0.000). The radius, minimum sample count and fallback factor barely matter.

**Table S10.** S5 sensitivity of the detector gain over 108 δ settings (secondary; test split). Share of settings in which ΔAUROC keeps its sign and significance.

| Model | All settings | *q* = 0.5% | 1% | 2% | 5% | ΔAUROC range | Verdict |
|---|---|---|---|---|---|---|---|
| MACE-MP-0 | 108/108 (100%) | 100% | 100% | 100% | 100% | +0.006 to +0.012 | Robust |
| ORB-v3 | 72/108 (67%) | 100% | 100% | 67% | 0% | −0.006 to +0.024 | Not robust |

This agrees with the permutation control: the ORB-v3 gain is fragile as well as non-specific to compression, while the small MACE-MP-0 gain is stable.

**Training-data overlap (secondary).** OMat24 records the Alexandria source of every frame. We checked the benchmark materials against those sources:
- 250 of our 9,155 materials (2.7%) are sources in the OMat24 validation subsets used for the ORB-v3 distance reference;
- in the official one-million-frame sample of the OMat24 *training* set (about 1% of it), 1,263 materials (13.8%) appear as sources. This is a lower bound, and the true overlap is likely much larger.

Whether a sampled training frame duplicates a benchmark structure depends on pressure. StructureMatcher, without volume rescaling, finds a match:
- for 52% of the overlapping materials at 0 GPa;
- for only 11% at 150 GPa.

Overlap therefore concerns mainly the low-pressure end of the benchmark.

Excluding the 1,469 materials found in either source changes no ORB-v3 result (Table S11). Overlapping materials have only 3–7 meV/atom lower error than the rest. ORB-v3's results are thus not independent of its training data, but they are not driven by it.

**Table S11.** ORB-v3 results with and without the materials found in OMat24 (test split; gate on calibration).

| | All materials | Overlap excluded |
|---|---|---|
| Structures (test) | 25,480 | 21,252 |
| *B*(150 GPa), gate | −0.095 | −0.085 |
| ΔAUROC (R2) | +0.018 [+0.012, +0.023] | +0.018 [+0.012, +0.024] |
| Energy MAE at 150 GPa (meV/atom) | 182 | 182 (seen materials: 180) |



**Failure threshold.**

**Threshold sweep (secondary).** At 150 GPa, 96% of MACE-MP-0 structures exceed the 25 meV/atom threshold, so F-abs becomes nearly uninformative at high pressure. Sweeping the threshold from 5 to 500 meV/atom (above 100 is exploratory) gives a consistent picture:
- **MACE-MP-0:** *C* exceeds the baseline within pressure bins at almost every threshold, by up to 0.06 at 100–150 GPa. At 100 meV/atom, within-pressure AUROC is 0.69–0.87 for *C* and 0.66–0.86 for the baseline.
- **ORB-v3:** the baseline stays near chance at every threshold up to 100 meV/atom. *C* reaches 0.67–0.71 only for rare catastrophic errors above 500 meV/atom (1–2% of structures).



**Second DFT reference.** Details of the WBM-MatPES analysis are given with its results in main-text Section 4.7 and in `research/results/E005_wbm_matpes.json`.

# S10. Failed and negative experiments

All of the following are reported as results; none was removed.

**Table S12.** Hypotheses and analyses that failed or were inconclusive.

| Item | Category | Outcome |
|---|---|---|
| Pressure blindness of uncertainty | confirmatory | Not supported (no score lost ranking ability) |
| Shared cross-model error rising with pressure (R1) | confirmatory | Not supported; metric shown to be scale-insensitive (below) |
| Compression-specific ORB-v3 detection gain | confirmatory + controls | Gain significant but ≈ 75% pressure tracking; robust in only 67% of settings |
| ORB-v3 confidence head for energy errors | secondary | At chance at every pressure |
| NC1 permutation control | confirmatory safeguard | Underpowered (singleton groups) |
| Uncertainty beyond chemistry (MACE-MP-0) | exploratory | Small (+0.014 AUROC); lookup ranks errors better |
| Reliability declining with degree of shift within pressure | exploratory | Not supported (AUROC 0.63/0.59/0.65 by δ tercile) |
| Calibration transfer for ORB-v3 | pre-registered exploratory | Coverage criterion not met (0.825 < 0.85) |
| δ flagging wrong phase rankings | descriptive | No (AUROC 0.39–0.55) |
| DFT savings at high pressure | exploratory | Negligible when > 90% of structures fail |
| Transfer test to held-out architectures (R4); negative controls NC2–NC5 | planned in v6 | Not performed |
| CHGNet evaluation | planned | Feasibility only |

**Shared error (R1) in full.**


**Confirmatory result.** On the test split, the pre-registered shared fraction *S*<sub>b</sub> does not rise with pressure (Table S13), so R1 is not supported.
- For the disjoint-data pair (MACE-MP-0, ORB-v3), the trend is −0.32 [−0.39, 0.00].
- For the pair sharing MPtrj (MACE-MP-0, MatterSim), *S*<sub>b</sub> falls monotonically to 0.50.

**Table S13.** Shared fraction *S*<sub>b</sub> on the test split, primary label (confirmatory). Independent errors give 0.5.

| Pair | Training data | 0 GPa | 50 | 100 | 150 | Trend [95% CI] |
|---|---|---|---|---|---|---|
| MACE-MP-0 / ORB-v3 | disjoint | 0.53 | 0.46 | 0.46 | 0.50 | −0.32 [−0.39, 0.00] |
| MACE-MP-0 / MatterSim | shared | 0.60 | 0.53 | 0.51 | 0.50 | −1.00 [−1.00, −0.89] |

![](../../../../paper/figures/fig6_r1_test.png)
**Figure S4.** Shared error on the test split. (a) Pre-registered shared fraction *S*<sub>b</sub> (confirmatory). (b) Within-pressure rank correlation of signed errors (exploratory).

**Limitation of the metric.** *S*<sub>b</sub> is not normalised for unequal error scales, a limitation that only became clear after the test. Above 100 GPa, MACE-MP-0's error variance is 45 to 3,270 times that of the other models, which pushes *S*<sub>b</sub> towards 0.5 regardless of how the errors relate.

**Scale-free versions (exploratory; Fig. S5).** These give a more nuanced picture.
- **MACE-MP-0 / ORB-v3 (disjoint data).** The errors become *anti*-correlated under compression (Pearson ρ = −0.26 at 100 GPa) and return to zero at 150 GPa. There is no rising trend on any measure.
- **MACE-MP-0 / MatterSim (share MPtrj).** The correlation is largest at 0 GPa (ρ = 0.32) and falls to about 0.07 under compression.
- **ORB-v3 / MatterSim (both trained on Alexandria-derived data).** This pair was not pre-registered for R1. Its correlation rises from 0.01 to 0.19, with trend +0.89 [+0.21, +0.96] on standardised errors. The rise is not significant on the rank-based or robust versions (trends +0.21 [−0.57, +0.79] and +0.86 [−0.14, +0.96]).

**Validation of the metrics (exploratory; Table S14).** For two error series with correlation ρ and variance ratio *r*, *S*<sub>b</sub> = (1 + *r* + 2ρ√*r*) / (2(1 + *r*)), which tends to 0.5 for *any* ρ as *r* grows. A simulation at the test sample size (3,640 per bin, 200 replicates) with *r* = 1, 45 and 3,270 (the observed range) confirms this:
- at *r* = 3,270, a strong shared component (ρ = 0.8) gives *S*<sub>b</sub> = 0.51, indistinguishable from independence;
- 2*S*<sub>z</sub> − 1 and the robust version recover ρ to within 0.01 for Gaussian errors and 0.02 for heavy-tailed (*t*<sub>3</sub>) errors;
- Spearman ρ is slightly low under heavy tails (0.76 for a true 0.8).

The pre-registered *S*<sub>b</sub> therefore could not have detected shared error at high pressure even if it existed. The scale-free results are the informative ones, but they remain exploratory; a confirmatory test would need a new protocol.

**Table S14.** Simulation of shared-error metrics with known correlation ρ and unequal error scales (exploratory; mean of 200 replicates).

| Errors | True ρ | Variance ratio | *S*<sub>b</sub> | ρ from *S*<sub>z</sub> | Spearman | ρ, robust |
|---|---|---|---|---|---|---|
| Gaussian | 0.5 | 1 | 0.750 | 0.501 | 0.484 | 0.501 |
| Gaussian | 0.5 | 3,270 | 0.509 | 0.501 | 0.483 | 0.501 |
| Gaussian | 0.8 | 1 | 0.900 | 0.800 | 0.786 | 0.800 |
| Gaussian | 0.8 | 45 | 0.617 | 0.800 | 0.786 | 0.800 |
| Gaussian | 0.8 | 3,270 | 0.514 | 0.800 | 0.785 | 0.800 |
| *t*<sub>3</sub> | 0.8 | 3,270 | 0.514 | 0.799 | 0.758 | 0.788 |

The protocol listed in advance what such a pattern would mean: shared bias limited to models with related training data points to the data, not the physics. The evidence here is weak, and shared errors are not ruled out: even the largest correlation explains under 4% of the error variance.

![](../../../../paper/figures/fig8_r1_scalefree.png)
**Figure S5.** Scale-free shared error on the test split (exploratory): Pearson correlation of signed errors within each pressure bin for each model pair, with 95% grouped-bootstrap bands.



# S11. Reproducibility and computational details

- **Compute.** A laptop CPU (Intel i5-8259U, 8 GB RAM) and free Kaggle T4 GPUs; no paid compute. MACE-MP-0 single points take about 0.2 s per structure on the CPU; the WBM-MatPES run of 18,980 structures, including δ and latent scores, took about 2.5 h.
- **Failed runs.** All 64,085 benchmark structures and all 18,980 WBM-MatPES structures were evaluated without failed predictions; no structure was excluded.
- **Repository contents.** Code (`pbu/`), protocols and tags, `freeze.json`, the run registry (`registry/runs.jsonl`, one line per run with code version, checkpoint, split hash and hardware), the experiment registry, per-structure predictions and scores (`results/stage2/*.parquet`, `research/results/wbm/`), result files, figure and manuscript scripts, dependency locks (`research/requirements_lock_*.txt`) and `REPRODUCE.md` with the command for every table and figure.
- **Tests.** 23 unit tests (`tests/`) cover stress units and sign conventions, enthalpy–energy conversion, δ and its fallback, AUROC and Holm correction, conformal quantiles (structure, weighted and group level), the shared-error metrics and simulation, the error decomposition, and the code locks that keep the test split closed until baselines are frozen.
- **Availability.** https://github.com/Anushrutghi/pressure-blind-uq


# S12. Information content and incremental value (exploratory)

Reproduced from `research/STEP4_RESULTS.md`.

Plan: `research/protocols/plan-step4-information-content.md` (commit f7619c2, written before any step-4 output).
Code: `pbu/step4_info.py` (8dfd415), `pbu/step4_f1only.py` (94b4da2, post-hoc correction, committed before running).
Outputs: `research/results/STEP4_information_content.json`, `research/results/STEP4_f1only.json`; logs in `research/logs/STEP4*.log`.
Status: **exploratory** (Alexandria test split, reused; no multiplicity correction). Bootstrap: 1,000 resamples grouped by chemical system, seed 20261219. Intervals for fitted models are conditional on the fitted maps.

Strata (test split): All n = 25,480 (3,193 chemsys after filtering); non-lanthanide N n = 11,543 (1,416); lanthanide L n = 13,937 (1,777). Incremental analyses use 25–150 GPa (strain undefined at 0 GPa).

## S12 · A. How much of u is composition? (R² of u on element indicators, strain, both; within pressure)

| Model | Stratum | 25 GPa elements / strain / both | 150 GPa elements / strain / both |
|---|---|---|---|
| MACE-MP-0 | All | 0.49 / 0.00 / 0.51 | 0.55 / 0.16 / 0.66 |
| MACE-MP-0 | N | 0.53 / 0.03 / 0.55 | 0.50 / 0.03 / 0.59 |
| MACE-MP-0 | L | 0.50 / 0.16 / 0.57 | 0.52 / 0.47 / 0.70 |
| ORB-v3 | All | — | 0.46 / 0.21 / 0.59 |

About half of the variance of u_lat is explained by which elements are present; in lanthanide compounds at high pressure strain explains another large share.

## S12 · B–C. What does u rank? (MACE-MP-0, within-pressure Spearman)

- **Against different labels at 150 GPa (All):** |ΔE| 0.49; per-element offset-corrected error 0.48; |material offset| 0.12; pressure-specific residual 0.04 (0.04–0.27 across pressures). *Corrected after the numerical audit: an earlier version mislabelled the material offset as a per-element offset; u does not merely encode element identity (see main text §4.3 and the erratum in research/STEP4_RESULTS.md).*
- **Partial correlation with |ΔE| at 150 GPa:** raw 0.49 → given lookup 0.36 → given strain + pressure mismatch 0.11 → given both 0.09. In N: 0.30 → 0.06 (given LF); in L: 0.56 → 0.11.
- **Tail recall (top 10% of u within each pressure, 25–150 GPa):** errors > 1 eV/atom (2,527 events): u 0.32, strain 0.21, lookup 0.32. **Errors > 10 eV/atom (185 events): u 0.96, strain 0.51, lookup 0.89.** None of the 185 has u = +∞; they concentrate in Y and lanthanide compounds (Y 66, Pr 53, Nd 52, Sm 47, La 43). ORB-v3 has no error > 10 eV/atom.

## S12 · D–E. Incremental value (fit on calibration, evaluate on test; mean within-pressure Spearman gain, AUROC gain for F-abs)

### D-1 Pre-specified feature set (strain + pressure mismatch) — see deviation D4.1

| Model | Stratum | u beyond LF | LF beyond u | labels beyond LF+u |
|---|---|---|---|---|
| MACE-MP-0 | All | +0.007 [0.004, 0.010] | +0.329 [0.309, 0.353] | +0.011 [0.008, 0.014] |
| MACE-MP-0 | N | +0.024 [0.016, 0.030] | +0.403 [0.365, 0.444] | +0.006 [0.002, 0.010] |
| MACE-MP-0 | L | +0.002 [−0.000, 0.004] | +0.311 [0.284, 0.338] | +0.010 [0.006, 0.013] |
| ORB-v3 | All | −0.006 [−0.009, −0.003] | +0.372 [0.353, 0.393] | +0.185 [0.172, 0.199] |
| ORB-v3 | N | +0.007 [0.003, 0.010] | +0.301 [0.259, 0.343] | +0.176 [0.158, 0.194] |
| ORB-v3 | L | +0.002 [−0.007, 0.011] | +0.380 [0.348, 0.409] | +0.159 [0.142, 0.177] |

### D-2 Practically label-free set (strain only) — the basis for conclusions

| Model | Stratum | Model Spearman: u / strain / strain+u / +lookup | u beyond strain | strain beyond u | lookup beyond strain+u |
|---|---|---|---|---|---|
| MACE-MP-0 | All | 0.378 / 0.479 / 0.525 / 0.572 | +0.046 [0.036, 0.055]; AUROC +0.013 | +0.146 [0.129, 0.165] | +0.048 [0.040, 0.057] |
| MACE-MP-0 | N | 0.257 / 0.480 / 0.531 / 0.557 | **+0.050 [0.036, 0.065]**; AUROC +0.019 | +0.273 [0.236, 0.311] | +0.026 [0.017, 0.036] |
| MACE-MP-0 | L | 0.429 / 0.479 / 0.503 / 0.555 | +0.024 [0.014, 0.034]; AUROC +0.006 [−0.002, 0.014] | +0.074 [0.058, 0.091] | +0.052 [0.041, 0.064] |
| ORB-v3 | All | 0.030 / 0.211 / 0.233 / 0.530 | +0.022 [0.013, 0.031] | +0.203 [0.179, 0.227] | +0.298 [0.276, 0.319] |
| ORB-v3 | N | 0.057 / 0.129 / 0.135 / 0.447 | +0.007 [0.001, 0.012] | +0.078 [0.036, 0.122] | +0.311 [0.277, 0.342] |
| ORB-v3 | L | 0.079 / 0.284 / 0.356 / 0.584 | +0.071 [0.055, 0.089]; AUROC +0.049 | +0.277 [0.238, 0.310] | +0.228 [0.202, 0.255] |

Excluding structures with |ΔE| > 10 eV/atom leaves the MACE-MP-0 increments of u unchanged to three decimals (LF beyond u rises by ≤ 0.015). ORB-v3 has no such errors, so its numbers are unaffected.

## S12 · F. Outlier robustness of the E004 interval scores (unseen pressures 125–150 GPa, test)

| Model | Scale | Coverage | Mean IS (meV) | Median IS | Mean IS excl. >10 eV |
|---|---|---|---|---|---|
| MACE-MP-0 | constant | 0.485 | 12,914 | 638 | 6,176 |
| MACE-MP-0 | pooled u (iso_u) | 0.744 | 9,563 | 1,069 | 3,429 |
| MACE-MP-0 | nearest bin | 0.817 | 9,010 | 1,369 | 3,101 |
| MACE-MP-0 | pressure-linear | 0.904 | 10,170 | 3,663 | 3,966 |
| MACE-MP-0 | **pre-registered (dev + u)** | **0.921** | **3,808** | 1,053 | 1,668 |
| ORB-v3 | constant | 0.574 | 647 | 163 | 647 |
| ORB-v3 | nearest bin | 0.830 | 471 | 305 | 471 |
| ORB-v3 | **pre-registered (dev)** | 0.825 | **461** | 294 | 461 |

The E004 ranking by mean IS survives removing > 10 eV/atom errors for MACE-MP-0 (pre-registered 1,668 vs best alternative 3,101). Medians favour narrow, under-covering intervals (constant), so the median IS is not a stand-alone criterion. The pre-registered MACE-MP-0 scale uses cross-model deviation, which is partly a reference-accuracy proxy — its interval advantage is real for this reference but not evidence about uncertainty.

## S12 · Summary (what u captures, what it misses)

1. **Captures:** composition (≈ 50% of its variance), compression in lanthanide compounds, and catastrophic failures (96% recall of > 10 eV/atom errors in the top decile).
2. **Misses:** much of the pressure-specific residual error (Spearman 0.04–0.27 across pressures; see main text §4.3).
3. **Adds beyond strain:** +0.05 Spearman (N, at threshold), +0.02 (L), below the pre-set meaningful level in the pooled set. Strain adds +0.07 to +0.27 beyond u.
4. **ORB-v3 head:** no stand-alone information; small conditional value in lanthanides (+0.07), unexplained.
5. **Labels beyond strain + u:** +0.03 to +0.05 (MACE-MP-0), +0.23 to +0.31 (ORB-v3).

## S12 · Deviations from the step-4 plan (`research/protocols/plan-step4-information-content.md`, commit f7619c2)

| # | Deviation | When identified | Effect |
|---|---|---|---|
| D4.0 | Implementation decisions, fixed in code before any step-4 output existed (commit 8dfd415): strain is undefined at 0 GPa, so incremental summaries cover 25–150 GPa; models are fitted within stratum; the lookup used as a training input is cross-fitted over 5 chemsys folds | Before running | Clarification; no outcome had been seen |
| D4.1 | **The pressure-mismatch feature F2 = \|P_model − P_target\| is not label-free in substance.** At the DFT-relaxed geometry the DFT pressure equals the target to within ≈ 0.5 GPa (median P_dft 0.2–0.4 GPa above target), so F2 ≈ \|P_model − P_DFT\|. That is the model's stress error, a label (the plan's L6). After a model relaxation F2 is zero by construction. The plan listed F2 as label-free; that classification was wrong. **Added (post hoc):** a strain-only incremental test (M_F1, M_F1+u, M_F1+u+LK), committed before it was run (94b4da2) | During the main run. The problem was recognised from the definition and the P_pred/P_dft medians, before the strain-only results existed. The main-run MACE increments (with F2) had been seen. | Conclusions about label-free value rest on the strain-only test. The F1 + F2 results are reported as "physics plus a stress-error proxy" |
| D4.2 | The plan's repeat of D–E on MatPES labels is infeasible: E005/E010 stored no predicted stress (no F2), and WBM-MatPES has no 0 GPa geometry (no F1). E010's pre-specified S2 (strain from 25 GPa vs u on MatPES labels) stands in | Before running (in code docstring) | Narrower reference-robustness evidence for incremental value |
| D4.3 | The E004 robust interval scores use the tagged E004 functions, imported unchanged (`git diff protocol-v7-E004 -- pbu/e004_extrap.py` empty) | — | None |


# S13. Second DFT reference: pre-registered replication E010

Reproduced from `research/E007_RESULTS.md`; protocol `research/protocols/protocol-E007.md` (tag `protocol-E007`).

**Study type:** prospective, hypothesis-informed replication. It is **not** an independent confirmation and **not** confirmatory: the materials are Alexandria calibration materials that were already seen (`research/E007_DATASET_INDEPENDENCE_AUDIT.md`).

## S13 · Execution record

| Item | Value |
|---|---|
| Frozen protocol | `research/protocols/protocol-E007.md`, commit **`525f6618216ed7ff91c90ae8fd6b09ad0a399a24`**, annotated tag `protocol-E007` (2026-12-17 13:39:07 +0545) |
| Run start | 13:39:10 +0545 (3 s after the tag), code unchanged from tag |
| Run end | ≈ 16:00 +0545. 19,239 structures, **0 failures**, ≈ 2.3 h CPU (log: 19,000 at 8,147 s) |
| Raw outputs sealed before analysis | `research/archive/E010_raw/` (read-only, `SHA256SUMS`), commit e661ad1. `e010_mace.parquet` SHA-256 `c8a15c297502681214014aaad377d4c51d8ffcfc658bdbd7f2776e95f00549fc` |
| Analysis | Single run of the frozen code (`git diff protocol-E007 -- pbu/e010_confirm.py` empty). Output `research/results/E010_confirmation.json`, log `research/logs/E010_analysis.log`, committed unedited (0fc2990) |
| Independent re-computation | `research/e010/independent_check.py` (committed before outcomes, feeeaa8) → `research/results/E010_independent_check.json`. **All five primary point estimates and both trends agree to ≥ 4 decimals** |
| Software | Python 3.11.15; torch 2.2.2; mace-torch 0.3.12; numpy 1.26.4; scipy 1.17.1; pandas 3.0.6; pymatgen 2026.10.24; ase 3.30.0; scikit-learn 1.9.1; macOS 15.8.1 x86_64 |
| Checkpoint | `20231203mace128L1_epoch199model`, SHA-256 `01bfe221…5845`. Latent reference `results/latent/mace_ref.npz` SHA-256 `9a6b0fa7…921a` |
| Seeds | 20261217 (primary bootstrap), 20261218 (secondary); 2,000 grouped resamples each |
| Deviations | None in execution or analysis (`research/E007_PROTOCOL_DEVIATIONS.md`) |

## S13 · Sample sizes and precision by stratum

| Stratum | Structures | Materials | Chemical systems | Per-pressure cells (25 … 150 GPa) | u = +∞ |
|---|---|---|---|---|---|
| N (no lanthanide) | 9,253 | 1,578 | 1,354 | 1,574 / 1,549 / 1,564 / 1,567 / 1,567 / 1,432 | 304 |
| L (lanthanide) | 9,986 | 1,858 | 1,686 | 1,720 / 1,633 / 1,638 / 1,715 / 1,719 / 1,561 | 37 |
| A (all) | 19,239 | 3,436 | 3,040 | — | 341 |

- **Cell minimum.** No cell is below the 300-structure minimum.
- **Precision of the strata.** The two strata are similar in size. Their intervals differ in width: H1-N 0.15 vs H1-L 0.10 (95% width). Some of this comes from the N stratum's lower and noisier correlations.

## S13 · The five primary decisions (fixed order)

Decision bounds are one-sided at α = 0.01 each (Bonferroni over five). Effect sizes come with 95% intervals.

| ID | Statistic | Effect size [95% CI] | Decision bounds [1%, 99%] | Verdict (frozen code, verbatim) | Meaning per protocol §5 |
|---|---|---|---|---|---|
| **H1-N** | Δ_N = B(150) − B(25), u, non-lanthanide; trend T_N | **+0.253 [+0.177, +0.328]**; T_N = +1.00 | [+0.165, +0.340] | `positive_established` | **Rise established**: blindness *not* replicated |
| **H1-L** | Δ_L, lanthanide; trend T_L | **+0.312 [+0.262, +0.362]**; T_L = +1.00 | [+0.255, +0.371] | `positive_established` | Rise established |
| **H3** | Δ_L − Δ_N | **+0.059 [−0.032, +0.147]** | [−0.048, +0.165] | `inconclusive` | Not established that the rise is larger with lanthanides |
| **H2-N** | G_N = mean_P [B(lookup) − B(u)], non-lanthanide | **+0.269 [+0.217, +0.318]** | [+0.204, +0.326] | `positive_established` | Lookup ranks errors better than u |
| **H2-L** | G_L, lanthanide | **−0.169 [−0.207, −0.134]** | [−0.215, −0.128] | `negative_established` | **u ranks errors better than the lookup** |

**Underlying B(P)** (Spearman of score with |ΔH|/atom against MatPES labels; 25, 50, 75, 100, 125, 150 GPa):

| | N | L |
|---|---|---|
| u (latent distance) | −0.07, 0.03, 0.07, 0.11, 0.16, 0.18 | 0.31, 0.42, 0.50, 0.59, 0.61, 0.63 |
| Lookup (fitted on the Alexandria test split) | 0.06, 0.24, 0.35, 0.45, 0.50, 0.49 | −0.09, 0.24, 0.45, 0.53, 0.47, 0.43 |

**Effect-size reading (commitment 11).**
- H1-N is a moderate rise from a very low level. Non-lanthanide u never exceeds B = 0.18, which is weak ranking even at 150 GPa.
- H1-L is a rise from a moderate to a fairly strong level.
- The H3 point estimate (+0.06) is small, and its interval includes 0.
- Both H2 effects are large (|G| ≈ 0.17–0.27), in opposite directions.

## S13 · Secondary analyses (pre-specified; 95% intervals; not decisions)

| ID | Quantity | N | L | A |
|---|---|---|---|---|
| S1 | u vs pressure-differenced label \|e(P) − e(25)\|: B(50 → 150) | 0.06 → 0.20; Δ +0.14 [+0.09, +0.20] | 0.49 → 0.59; Δ +0.10 [+0.06, +0.14] | 0.34 → 0.47; Δ +0.13 [+0.10, +0.16] |
| S2 | Label-free strain25: B(50 → 150) | 0.27 → 0.58 | 0.31 → 0.47 | 0.38 → 0.57 |
| S2 | Mean B(strain25) − B(u), P ≥ 50 | **+0.36 [+0.31, +0.41]** | **−0.13 [−0.17, −0.10]** | +0.05 [+0.02, +0.08] |
| S3 | V_seed B(25 → 150) | 0.09 → 0.24 | 0.31 → 0.60 | 0.26 → 0.53 |
| S4 | H1 rule, all structures | — | — | Δ +0.30 [+0.26, +0.33], T = +1.00 (rise) |
| S5 | Excluding e > 10 eV/atom (367 structures) | Δ_u +0.24, T +1.00, G +0.27 | Δ_u +0.20, T +0.77, G −0.18 | — |
| S6 | Signed-error agreement MatPES vs Alexandria, same materials (25 → 150 GPa) | 0.69, 0.82, 0.91, 0.94, 0.96, 0.97 | **0.15, 0.31, 0.49, 0.65, 0.74, 0.80** | — |

**Context: MACE error size against MatPES labels (MAE / median, meV/atom).**

| Stratum | 25 GPa | 150 GPa |
|---|---|---|
| N | 114 / 79 | 1,010 / 315 |
| L | 762 / 544 | 7,131 / 1,861 |

The lanthanide errors against MatPES are far larger than against Alexandria. That is consistent with the references disagreeing for lanthanides (S6), not with a property of the model alone.

## S13 · Reference-specific classification (commitment 13)

| Finding | Class | Reason |
|---|---|---|
| H1-N (non-lanthanide rise) | **(a), with a caveat at low pressure** | The references agree well for non-lanthanide structures from 75 GPa up (S6 ≥ 0.91), so the rise mainly reflects model-uncertainty behaviour. At 25 GPa agreement is 0.69, and B(25) = −0.07 differs from Alexandria's +0.26 for the *same materials*. Part of Δ_N comes from a reference-dependent starting point. |
| H1-L (lanthanide rise) | **(c) not separable** | Inter-reference agreement for lanthanides is 0.15–0.80, and MatPES-label errors are about 7× the Alexandria ones. u could be ranking model error, reference offsets that correlate with element identity, or both. |
| H3 | (c) | It is built on H1-L. |
| H2-N (lookup > u) | **(a)** | The lookup was fitted on the Alexandria test split, different materials. The references agree for non-lanthanide structures. |
| H2-L (u > lookup) | **(b)/(c)** | The lookup carries *Alexandria-specific* per-element error levels. For lanthanides those differ strongly from MatPES (S6), so the lookup is transferred across references where the references disagree. This is evidence of reference disagreement as much as of u's skill. |
| S2-N (strain ≫ u) | (a) | As for H2-N. |

## S13 · Summary

**All five primary decisions:**

| ID | Hypothesis | Verdict | Effect size [95% CI] |
|---|---|---|---|
| H1-N | Non-lanthanide blindness | **Not replicated**; rise established | +0.25 [+0.18, +0.33] |
| H1-L | Lanthanide blindness | Rise established | +0.31 [+0.26, +0.36] |
| H3 | Larger rise with lanthanides | Inconclusive | +0.06 [−0.03, +0.15] |
| H2-N | Lookup better than u (non-lanthanide) | Lookup better | +0.27 [+0.22, +0.32] |
| H2-L | Lookup better than u (lanthanide) | u better | −0.17 [−0.21, −0.13] |

Interpretation follows the frozen rules (protocol §10) in `research/E007_CLAIM_ASSESSMENT.md`.


# S14. Analyses added after the second review

The second review and the final audit and re-audit were performed by separate instances of an AI assistant, not by human reviewers (see the main text, *Use of AI tools*).

## S14.1 E011: strain from MACE-MP-0's own relaxations (pre-registered exploratory)

Protocol `research/protocols/protocol-E011.md` (tag `protocol-E011`); code `pbu/e011_model_strain.py`; raw outputs `research/results/e011/` (committed before the single analysis run); result `research/results/E011_model_strain.json`.

| Class | Materials | B(S_m) 50/100/150 | B(S_DFT) 50/100/150 | B(u) 50/100/150 | G = B(S_m) − B(u) [95% CI] | Verdict | S_DFT − S_m [95% CI] | ρ(S_m,S_DFT) 50/100/150 | Converged rows | S_m > 0.6 rows (mean \|ΔE\|, meV) |
|---|---|---|---|---|---|---|---|---|---|---|
| non-lanthanide | 120 | 0.40 / 0.54 / 0.45 | 0.45 / 0.59 / 0.59 | 0.17 / 0.20 / 0.33 | +0.230 [+0.062, +0.390] | model strain better | 0.078 [0.042, 0.118] | 0.97 / 0.96 / 0.90 | 0.88 | 58 (865) |
| lanthanide | 120 | 0.42 / 0.32 / 0.24 | 0.48 / 0.64 / 0.61 | 0.43 / 0.53 / 0.55 | -0.173 [-0.305, -0.040] | u better | 0.247 [0.181, 0.317] | 0.93 / 0.84 / 0.77 | 0.95 | 22 (2157) |

S4 (converged only): G = +0.285 (N), -0.113 (L). S5 (rank-average minus better single score) per pressure: N +0.018, -0.035, +0.023; L +0.059, -0.055, -0.130.

## S14.2 Nonlinear sensitivity of incremental value (post hoc)

Gradient-boosted trees replace linear/logistic models in the strain-only test (`pbu/step4_nonlinear.py`).

| Stratum | u beyond strain | strain beyond u | lookup beyond strain + u |
|---|---|---|---|
| all | +0.069 [0.058, 0.079] | +0.170 [0.154, 0.188] | +0.041 [0.033, 0.049] |
| non-lanthanide | +0.045 [0.028, 0.060] | +0.300 [0.266, 0.332] | +0.042 [0.030, 0.054] |
| lanthanide | +0.056 [0.043, 0.071] | +0.102 [0.083, 0.121] | +0.043 [0.032, 0.055] |

## S14.3 Catastrophic-tail robustness (post hoc)

185 events (> 10 eV/atom), 116 materials, 85 chemical systems; 0 with u = +∞. Recall of the top fraction within each pressure:

| Score | 1eV_top5 | 1eV_top10 | 1eV_top20 | 5eV_top5 | 5eV_top10 | 5eV_top20 | 10eV_top5 | 10eV_top10 | 10eV_top20 | 95% CI (10 eV, top 10%) |
|---|---|---|---|---|---|---|---|---|---|---|
| u_lat_max | 0.15 | 0.32 | 0.52 | 0.59 | 0.83 | 0.96 | 0.77 | 0.96 | 1.00 | [0.92, 0.99] |
| strain | 0.10 | 0.21 | 0.46 | 0.12 | 0.42 | 0.87 | 0.11 | 0.51 | 0.94 | [0.37, 0.69] |
| lookup | 0.19 | 0.32 | 0.48 | 0.56 | 0.74 | 0.82 | 0.72 | 0.89 | 0.91 | [0.81, 0.93] |
| delta_max_mptrj | 0.06 | 0.12 | 0.29 | 0.05 | 0.08 | 0.24 | 0.04 | 0.06 | 0.21 | [0.02, 0.12] |
| element_rarity | 0.03 | 0.11 | 0.23 | 0.01 | 0.09 | 0.20 | 0.01 | 0.06 | 0.16 | [0.01, 0.10] |

## S14.4 Per-element offset alignment between references: first version (superseded)

This version gave each structure the unweighted mean of per-element offsets, ignoring stoichiometry; it is wrong (final audit, item V1) and is kept only for transparency. See S14.5.

Offsets estimated on E005 materials, applied to E010 materials.

| Class | P (GPa) | n | agreement raw → aligned | MAE ratio raw → aligned | B(u) Alexandria / MatPES / MatPES aligned |
|---|---|---|---|---|---|
| non_lanthanide | 25 | 1574 | 0.69 → 0.64 | 2.1 → 4.2 | 0.26 / -0.07 / -0.32 |
| non_lanthanide | 50 | 1549 | 0.82 → 0.73 | 1.6 → 2.9 | 0.20 / 0.03 / -0.18 |
| non_lanthanide | 75 | 1564 | 0.91 → 0.76 | 1.3 → 2.0 | 0.16 / 0.07 / -0.09 |
| non_lanthanide | 100 | 1567 | 0.94 → 0.71 | 1.2 → 1.7 | 0.17 / 0.11 / 0.03 |
| non_lanthanide | 125 | 1567 | 0.96 → 0.68 | 1.2 → 1.6 | 0.20 / 0.16 / 0.08 |
| non_lanthanide | 150 | 1432 | 0.97 → 0.66 | 1.1 → 1.4 | 0.24 / 0.18 / 0.08 |
| lanthanide | 25 | 1720 | 0.15 → 0.18 | 17.5 → 10.8 | 0.19 / 0.31 / 0.31 |
| lanthanide | 50 | 1633 | 0.31 → 0.36 | 10.1 → 6.4 | 0.29 / 0.42 / 0.36 |
| lanthanide | 75 | 1638 | 0.49 → 0.57 | 5.9 → 3.8 | 0.41 / 0.50 / 0.36 |
| lanthanide | 100 | 1715 | 0.65 → 0.67 | 4.6 → 3.5 | 0.49 / 0.59 / 0.34 |
| lanthanide | 125 | 1719 | 0.74 → 0.72 | 3.2 → 2.6 | 0.50 / 0.61 / 0.34 |
| lanthanide | 150 | 1561 | 0.80 → 0.73 | 2.5 → 2.2 | 0.51 / 0.62 / 0.35 |

## S14.5 Stoichiometry-weighted offset alignment (post hoc; corrects S14.4)

Per pressure, the per-atom difference between the references' errors is regressed on element atom fractions (E005 materials) and applied to the disjoint E010 materials. Script `research/audit/reference_offset_alignment_v2.py` (committed before running, after the (AI) auditor's numbers were known).

Out-of-sample R²: huber: N_25 0.87, L_25 0.97, N_50 0.88, L_50 0.59, N_75 0.67, L_75 0.29, N_100 0.38, L_100 0.07, N_125 0.22, L_125 0.04, N_150 0.12, L_150 0.02; ols: N_25 0.84, L_25 0.97, N_50 0.62, L_50 0.67, N_75 -0.81, L_75 0.40, N_100 -4.54, L_100 0.26, N_125 -5.65, L_125 0.23, N_150 -5.19, L_150 0.22

| Fit | Class | P | agreement raw → aligned | MAE ratio raw → aligned | B(u) Alexandria / MatPES raw / aligned |
|---|---|---|---|---|---|
| huber | N | 25 | 0.69 → 0.97 | 2.1 → 1.1 | 0.26 / -0.07 / 0.27 |
| huber | N | 50 | 0.82 → 0.98 | 1.6 → 1.1 | 0.20 / 0.03 / 0.19 |
| huber | N | 75 | 0.91 → 0.98 | 1.3 → 1.1 | 0.16 / 0.07 / 0.15 |
| huber | N | 100 | 0.94 → 0.98 | 1.2 → 1.1 | 0.17 / 0.11 / 0.15 |
| huber | N | 125 | 0.96 → 0.98 | 1.2 → 1.1 | 0.20 / 0.16 / 0.19 |
| huber | N | 150 | 0.97 → 0.98 | 1.1 → 1.1 | 0.24 / 0.18 / 0.22 |
| huber | L | 25 | 0.15 → 0.61 | 17.5 → 2.0 | 0.19 / 0.31 / 0.32 |
| huber | L | 50 | 0.31 → 0.74 | 10.1 → 2.7 | 0.29 / 0.42 / 0.43 |
| huber | L | 75 | 0.49 → 0.83 | 5.9 → 2.5 | 0.41 / 0.50 / 0.48 |
| huber | L | 100 | 0.65 → 0.88 | 4.6 → 3.0 | 0.49 / 0.59 / 0.55 |
| huber | L | 125 | 0.74 → 0.91 | 3.2 → 2.4 | 0.50 / 0.61 / 0.57 |
| huber | L | 150 | 0.80 → 0.92 | 2.5 → 2.1 | 0.51 / 0.62 / 0.57 |
| ols | N | 25 | 0.69 → 0.92 | 2.1 → 1.1 | 0.26 / -0.07 / 0.26 |
| ols | N | 50 | 0.82 → 0.79 | 1.6 → 1.4 | 0.20 / 0.03 / -0.00 |
| ols | N | 75 | 0.91 → 0.48 | 1.3 → 2.0 | 0.16 / 0.07 / -0.22 |
| ols | N | 100 | 0.94 → 0.26 | 1.2 → 3.1 | 0.17 / 0.11 / -0.18 |
| ols | N | 125 | 0.96 → 0.26 | 1.2 → 3.2 | 0.20 / 0.16 / -0.13 |
| ols | N | 150 | 0.97 → 0.25 | 1.1 → 3.1 | 0.24 / 0.18 / -0.09 |
| ols | L | 25 | 0.15 → 0.54 | 17.5 → 2.1 | 0.19 / 0.31 / 0.26 |
| ols | L | 50 | 0.31 → 0.55 | 10.1 → 2.9 | 0.29 / 0.42 / 0.31 |
| ols | L | 75 | 0.49 → 0.42 | 5.9 → 3.3 | 0.41 / 0.50 / 0.26 |
| ols | L | 100 | 0.65 → 0.31 | 4.6 → 3.8 | 0.49 / 0.59 / 0.29 |
| ols | L | 125 | 0.74 → 0.33 | 3.2 → 2.8 | 0.50 / 0.61 / 0.30 |
| ols | L | 150 | 0.80 → 0.38 | 2.5 → 2.3 | 0.51 / 0.62 / 0.29 |

Neither fit was designated primary before running; Huber is reported as primary because the difference is heavy-tailed (median-based out-of-sample R² below; script `research/audit/alignment_estimator_sensitivity.py`). Intervals refitting the alignment in each resample are essentially identical (N [−0.121, +0.024], L [+0.203, +0.306]).

B(150) − B(25) with 95% CI (1,000 chemsys resamples):

| Fit | Class | MatPES raw | MatPES aligned | Alexandria |
|---|---|---|---|---|
| huber | N | +0.253 [+0.176, +0.326] | -0.049 [-0.119, +0.017] | -0.025 [-0.097, +0.044] |
| huber | L | +0.312 [+0.264, +0.357] | +0.253 [+0.198, +0.311] | +0.327 [+0.266, +0.393] |
| ols | N | +0.253 [+0.176, +0.326] | -0.348 [-0.428, -0.275] | -0.025 [-0.097, +0.044] |
| ols | L | +0.312 [+0.264, +0.357] | +0.027 [-0.035, +0.095] | +0.327 [+0.266, +0.393] |
