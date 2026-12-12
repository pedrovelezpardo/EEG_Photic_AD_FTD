Table: Table 2. Characteristics of the participants included in the analysis of the photic recordings.

| Characteristic | CN (n = 29) | AD (n = 35) | FTD (n = 21) | p |
|---|---|---|---|---|
| Women, n (%) | 11 (38) | 23 (66) | 8 (38) | 0.042 |
| Age, years, mean (SD) | 67.9 (5.4) | 66.3 (8.0) | 64.5 (7.9) | 0.366 |
| MMSE, median (P25–P75) | 30 (30–30) | 20 (16–20) | 22 (20–24) | < 0.001ᵃ |
| Photic recording, min, median (P25–P75) | 6.3 (5.7–7.2) | 5.7 (1.7–6.9) | 4.1 (1.4–6.2) | 0.007 |
| Interpolated channels, n, median (P25–P75) | 2 (0–2) | 2 (1–3) | 2 (2–3) | 0.011 |
| ICA components removed, n, median (P25–P75) | 6 (4–8) | 7 (4–10) | 7 (5–10) | 0.310 |
| Participants with a DI at 5/10/15/20 Hz, n | 27/29/29/28 | 34/32/33/34 | 20/21/20/21 |  |
| Clean epochs at 10 Hz, median (P25–P75) | 2 (2–3) | 2 (2–2) | 2 (2–2) | 0.225 |
| Resting recording, min, median (P25–P75) | 13.8 (13.2–14.7) | 13.8 (12.5–15.1) | 11.4 (10.4–13.8) | 0.015 |
| Resting recordings analyzed, n | 28 | 35 | 22 |  |

Chi-square test for sex and Kruskal–Wallis tests for the other characteristics. Mean (SD) is shown when the Shapiro–Wilk test did not reject normality in any group; otherwise median (P25–P75). DI, driving index; ICA, independent component analysis; MMSE, Mini-Mental State Examination. ᵃ AD vs FTD, Mann–Whitney test.

Table: Table 3. Photic driving index by group and stimulation frequency.

|  | 5 Hz | 10 Hz | 15 Hz | 20 Hz |
|---|---|---|---|---|
| Participants with data, n (CN/AD/FTD) | 27/34/20 | 29/32/21 | 29/33/20 | 28/34/21 |
| Median (P25–P75) |  |  |  |  |
|  CN | 3.76 (2.19–6.32) | 9.52 (4.01–11.83) | 3.80 (2.44–6.72) | 4.75 (3.51–10.10) |
|  AD | 2.69 (1.19–5.11) | 3.83 (2.42–8.61) | 5.33 (3.79–8.46) | 3.15 (2.09–7.09) |
|  FTD | 3.27 (1.38–5.02) | 4.12 (1.39–7.72) | 3.04 (1.69–6.57) | 3.60 (2.53–10.46) |
| Geometric mean (95% CI), mixed model |  |  |  |  |
|  CN | 3.19 (2.18 to 4.69) | 8.72 (6.04 to 12.58) | 3.98 (2.76 to 5.74) | 5.44 (3.75 to 7.89) |
|  AD | 2.24 (1.59 to 3.15) | 4.02 (2.84 to 5.68) | 5.28 (3.75 to 7.44) | 4.18 (2.97 to 5.87) |
|  FTD | 2.83 (1.82 to 4.40) | 3.74 (2.43 to 5.76) | 3.43 (2.21 to 5.32) | 4.12 (2.67 to 6.34) |
| Ratio of geometric means (95% CI) |  |  |  |  |
|  AD/CN | 0.70 (0.42 to 1.17) | 0.46 (0.28 to 0.77) | 1.33 (0.80 to 2.20) | 0.77 (0.46 to 1.27) |
|   Adjusted p | 0.305 | 0.012 | 0.305 | 0.305 |
|  FTD/CN | 0.89 (0.50 to 1.58) | 0.43 (0.24 to 0.76) | 0.86 (0.49 to 1.53) | 0.76 (0.43 to 1.34) |
|   Adjusted p | 0.679 | 0.014 | 0.679 | 0.673 |
|  AD/FTD | 0.79 (0.45 to 1.38) | 1.07 (0.62 to 1.87) | 1.54 (0.88 to 2.69) | 1.01 (0.59 to 1.76) |
|   Adjusted p | 0.820 | 0.960 | 0.521 | 0.960 |

Geometric means and their ratios come from the linear mixed model of the log DI with group, stimulation frequency and their interaction, age, sex and the number of clean epochs as fixed effects and a random intercept per participant. Group × frequency interaction, F(6, 235.3) = 2.98, p = 0.008. p values were adjusted with the Benjamini–Hochberg procedure across the four frequencies. The planned model on the raw scale is reported in Supplementary Table S6. DI, driving index.

Table: Table 4. Three-class classification (AD, FTD, CN) by feature set and model.

| Features | Model | Balanced accuracy (95% CI) | Macro-F1 (95% CI) | AUC (95% CI) |
|---|---|---|---|---|
| Resting (42) | Elastic-net logistic regressionᵃ | 0.425 (0.320 to 0.534) | 0.426 (0.321 to 0.533) | 0.620 (0.533 to 0.712) |
|  | SVM-RBF | 0.541 (0.435 to 0.648) | 0.539 (0.430 to 0.647) | 0.651 (0.560 to 0.745) |
|  | Random forest | 0.514 (0.407 to 0.623) | 0.510 (0.400 to 0.616) | 0.665 (0.577 to 0.754) |
|  | Gradient boosting | 0.466 (0.362 to 0.572) | 0.463 (0.350 to 0.566) | 0.644 (0.554 to 0.740) |
|  | XGBoost | 0.448 (0.353 to 0.545) | 0.437 (0.337 to 0.531) | 0.638 (0.547 to 0.727) |
| Photic (186) | Elastic-net logistic regression | 0.379 (0.279 to 0.481) | 0.383 (0.287 to 0.480) | 0.565 (0.476 to 0.653) |
|  | SVM-RBF | 0.415 (0.318 to 0.513) | 0.407 (0.318 to 0.499) | 0.589 (0.504 to 0.674) |
|  | Random forest | 0.472 (0.368 to 0.579) | 0.471 (0.363 to 0.573) | 0.680 (0.591 to 0.767) |
|  | Gradient boosting | 0.515 (0.410 to 0.621) | 0.519 (0.401 to 0.627) | 0.714 (0.620 to 0.800) |
|  | XGBoost | 0.502 (0.401 to 0.603) | 0.493 (0.383 to 0.598) | 0.698 (0.603 to 0.790) |
| Combined (228) | Elastic-net logistic regression | 0.356 (0.255 to 0.456) | 0.360 (0.262 to 0.455) | 0.513 (0.425 to 0.603) |
|  | SVM-RBF | 0.497 (0.397 to 0.599) | 0.494 (0.390 to 0.592) | 0.627 (0.539 to 0.715) |
|  | Random forest | 0.504 (0.398 to 0.609) | 0.500 (0.389 to 0.608) | 0.683 (0.590 to 0.773) |
|  | Gradient boosting | 0.420 (0.327 to 0.513) | 0.408 (0.315 to 0.500) | 0.643 (0.550 to 0.738) |
|  | XGBoost | 0.491 (0.393 to 0.591) | 0.482 (0.377 to 0.584) | 0.685 (0.590 to 0.775) |

Leave-one-subject-out cross-validation, n = 83. 95% confidence intervals from bootstrap resamples of participants. Chance balanced accuracy is 0.333. Number of features in parentheses. Label permutation against chance (500 permutations): elastic net with photic features (H4), p = 0.196; elastic net with combined features, p = 0.321; SVM-RBF with combined features, p = 0.010. Gain of the combined over the resting set (H5, paired permutation, 5000 permutations): elastic net Δ = −0.069, one-sided p = 0.903; SVM-RBF Δ = −0.044, one-sided p = 0.781. ᵃ Model named in the analysis plan. AUC, macro-averaged one-vs-rest area under the receiver operating characteristic curve; SVM-RBF, support vector machine with a radial basis function kernel.
