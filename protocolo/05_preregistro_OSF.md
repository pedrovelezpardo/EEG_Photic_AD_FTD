# Pre-registro retrospectivo — OSF Registries

**Tipo de pre-registro:** Análisis secundario de datos abiertos con plan ejecutado.
**Plataforma sugerida:** OSF Registries (https://osf.io/registries/).
**Plantilla:** OSF Prereg o AsPredicted (recomiendo OSF Prereg por su flexibilidad).

> **Nota crítica para el equipo:** este pre-registro se considera RETROSPECTIVO porque los análisis ya se ejecutaron. **Esto debe declararse explícitamente** y el documento debe diferenciar claramente entre:
> - Hipótesis pre-especificadas en el protocolo de diseño (fechadas 12 de mayo de 2026).
> - Análisis ejecutados con timestamps de los archivos resultantes.
>
> Aunque no es un pre-registro a priori puro, declararlo abiertamente y vincular el commit-hash de GitHub con los timestamps reduce significativamente la sospecha de HARKing.

---

## 1. Title

Selective alpha-band photic driving deficit shared between Alzheimer's disease and frontotemporal dementia: secondary analysis of OpenNeuro ds004504 + ds006036.

## 2. Authors and affiliations

Pedro Velez Pardo¹, [Co-investigador 1]¹, [Co-investigador 2]¹, [Neuropsicólogo]², Universidad CES, Medellín, Colombia.

## 3. Description

We will conduct a secondary analysis of two complementary OpenNeuro EEG datasets (ds004504 resting; ds006036 photic stimulation) containing identical 88 participants with Alzheimer's disease, frontotemporal dementia, or cognitively normal status. We will characterize the photic driving response across groups and assess its incremental classification value over resting-state EEG features.

## 4. Hypotheses

**H1 (primary, mechanistic).** The driving index in posterior channels (O1, O2, P3, P4, Pz, P7, P8) at 10 Hz photic stimulation, computed as power at stimulation frequency divided by median power in surrounding band (±2 Hz, excluding ±0.5 Hz around peak), will be reduced in AD and FTD relative to CN.

**H2 (primary, mechanistic).** The theta/alpha power ratio during PHOTO 10Hz in posterior channels will be elevated in AD and FTD relative to CN, after adjustment for age and sex.

**H3 (secondary, mechanistic).** The individual alpha frequency (IAF) during photic stimulation will be reduced in AD and FTD relative to CN (alpha slowing).

**H4 (secondary, predictive).** A leave-one-subject-out cross-validated classifier using EEG features will achieve balanced accuracy significantly above chance (1/3) for three-class classification (AD/CN/FTD).

**H5 (secondary, predictive).** The combination of resting-state features (ds004504) and photic features (ds006036) will yield superior classification performance compared to resting features alone.

**H6 (exploratory).** Photic driving index in AD will correlate with cognitive severity (MMSE), controlling for age.

## 5. Design

- Cross-sectional, observational, three-group comparative design.
- Secondary analysis of publicly available OpenNeuro datasets (CC0 license).
- The original recording protocol was approved by AHEPA University Hospital ethics committee under protocol 142/12-04-2023.

## 6. Sampling

Sample size is fixed by the available datasets (88 subjects: 36 AD, 29 CN, 23 FTD). No sample size calculation; this is a power-limited secondary analysis. Retrospective power analysis indicates >80% power to detect Cohen's d ≥ 0.7 for two-group comparisons.

## 7. Variables

### 7.1 Predictor of interest
- Diagnostic group (AD / CN / FTD).

### 7.2 Covariates (mandatory adjustment)
- Age (continuous, years).
- Sex (M/F).
- Number of clean epochs analyzed (proxy for data quality).

### 7.3 Outcome variables

**Primary outcomes:**
- Photic Driving Index (DI) at 5, 10, 15, 20 Hz in posterior ROI.
- Theta/Alpha power ratio (TAR) in posterior ROI during PHOTO 10Hz.

**Secondary outcomes:**
- Individual Alpha Frequency (IAF) in posterior ROI.
- wPLI functional connectivity at 10 Hz between ROIs.
- LOSO classification accuracy (balanced accuracy, macro-F1, AUC).

### 7.4 Variables NOT used as predictors of diagnosis
- MMSE (used only as descriptor and within-AD severity analysis to avoid mathematical confounding with group label, since MMSE perfectly separates CN from AD by definition).

## 8. Analysis plan

### 8.1 Pre-processing
- MNE-Python 1.12.1 pipeline from raw data.
- Filter 1–45 Hz + notch 50 Hz.
- Bad channel detection (z-score on RMS > 3.5 from median, MAD-scaled); spline interpolation if ≤ 4 bad channels (else subject excluded).
- ICA Infomax extended (15 components, random_state=42).
- Automatic component rejection: EOG-correlated (Fp1/Fp2 threshold 2.5) and muscle (threshold 0.5).
- **Protective rule:** components with dominant peak at any stimulation frequency (±1.5 Hz of 5, 10, 15, 20 Hz) are NOT rejected, to preserve SSVEP responses.

### 8.2 Epoch selection
- Photic blocks delimited by Photo/HV mark gap (> 3× expected pulse interval).
- Eyes-closed segments within blocks (500 ms buffer around eye state transitions).
- 2-s epochs, no overlap.
- Rejection: peak-to-peak > 150 μV; kurtosis > 5; eye_movement events within epoch.

### 8.3 Feature extraction
- PSD via Welch (2-s window, no overlap).
- Absolute and relative power: δ (1–4), θ (4–8), α (8–13), β (13–30) Hz.
- TAR = P(theta)/P(alpha); slow/fast ratio.
- IAF: argmax of PSD in [7, 13] Hz.
- DI(f_stim) = PSD(f_stim) / median(PSD in [f_stim±2, excluding ±0.5]).
- Harmonic DI at 2f, 3f.
- wPLI in [9, 11] Hz between ROI pairs.

### 8.4 Statistical models
- **Primary:** Linear mixed-effects (lme4 in R) with random intercept per subject:
  `DI ~ group × frequency + age + sex + n_epochs_total + (1|subject)`
- **Secondary:** OLS adjusted by age, sex, n_epochs.
- Effect sizes: partial η² with 95% CI.
- Post-hoc: Tukey HSD via emmeans.
- Multiple comparisons: Benjamini-Hochberg FDR across 4 frequencies.

### 8.5 Classification
- LOSO cross-validation.
- 5 models: Logistic Regression Elastic Net, SVM-RBF, Random Forest, Gradient Boosting, XGBoost.
- 3 feature sets: rest_only (42), photic_only (186), combined (228).
- **Primary model:** SVM-RBF (chosen for valid probability calibration; XGBoost showed defective AUC).
- Pipeline: median imputation → StandardScaler → classifier.
- Metrics: balanced accuracy, macro-F1, AUC (one-vs-rest).
- **Bootstrap CI95%:** 10,000 iterations of subject resampling.
- **Permutation test:** 500 label permutations on SVM-RBF combined.
- **Incremental value:** McNemar exact test (rest vs combined).

### 8.6 Sensitivity analyses (pre-specified)
1. Exclude AD subjects < 55 years.
2. Exclude FTD subjects < 55 years.
3. Exclude AD with MMSE < 10.
4. Stratify by sex (male only, female only).
5. Restrict to subjects with ≤ 3 bad channels.
6. Restrict to subjects with ≤ 10 ICA components rejected.

## 9. Inferential criteria

- **Primary hypotheses:** considered confirmed if FDR-adjusted p < 0.05 AND effect estimate in hypothesized direction AND CI95% does not include 0.
- **Secondary hypotheses:** p < 0.05 considered evidence, but interpreted in context of sensitivity analyses.
- **H4 (classification):** confirmed if 95% bootstrap CI of balanced accuracy excludes 1/3 AND permutation p < 0.05.
- **H5 (incremental value):** confirmed if McNemar exact p < 0.05 AND combined balanced accuracy numerically exceeds rest by ≥ 0.05.

## 10. Pre-registered exclusion criteria
- Insufficient clean data (< 2 s/frequency in photic; < 60 s in resting after artifact rejection).
- Diagnosis not in {AD, CN, FTD}.
- > 4 bad channels (> 20% of montage).

## 11. Data and code availability

- Datasets: openneuro.org/datasets/ds004504 and openneuro.org/datasets/ds006036 (CC0).
- Code: github.com/[username]/EEG_Photic_AD_FTD (to be made public at submission).
- Analysis log: timestamped commits at GitHub.

## 12. Acknowledged limitations / Possible deviations

- Some component classification decisions in ICA are subjective; we used automatic thresholds and report sensitivity.
- The sample is single-site without external validation.
- Photic block durations are short (~5 s eyes-closed per frequency per subject).
- Results from XGBoost AUC are not interpretable due to a probability calibration issue; we report XGBoost balanced accuracy only.

## 13. Timestamps (proof of analysis sequence)

- Protocol documents created: 12 May 2026 (commits in GitHub).
- Pipeline scripts versioned: 12 May 2026.
- Analysis executed: 12-13 May 2026 (Colab notebook timestamps + sandbox logs).
- Final results compiled: 13 May 2026.

These timestamps will be linked to the OSF registration at submission.

## 14. Author contributions

[To be completed once final author list is established]

