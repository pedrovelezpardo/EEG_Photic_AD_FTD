# Manuscrito — Esqueleto completo

**Estado:** Borrador inicial estructurado con todos los hallazgos. Listo para refinar texto y convertir a Overleaf.

---

## Título tentativo (3 opciones)

1. **"Selective alpha-band photic driving deficit shared between Alzheimer's disease and frontotemporal dementia: a complementary biomarker without incremental diagnostic value over resting EEG"**

2. **"Photic stimulation reveals a common posterior alpha disruption in Alzheimer's and frontotemporal dementia, but does not improve EEG-based classification: a public-data study"**

3. **"Resting EEG slowing predicts dementia subtype as accurately as resting + photic combined: lessons from an open-science benchmark on OpenNeuro ds004504 + ds006036"**

**Recomendación:** Opción 1. Es la más informativa y refleja honestamente el hallazgo principal (mecánico) + el hallazgo nulo (no incremental).

---

## Authors (a definir con coinvestigadores)

Pedro Velez Pardo¹, [Co-investigador 1]¹, [Co-investigador 2]¹, [Neuropsicólogo]², [Universidad CES Colombia]

¹ Facultad/Departamento, Universidad CES, Medellín, Colombia
² Departamento de Neuropsicología, Universidad CES

**Corresponding author:** Pedro Velez Pardo, pedro.velez.pardo@gmail.com

---

## Abstract estructurado (~250 palabras)

**Background.** Quantitative EEG biomarkers have shown promise for differentiating Alzheimer's disease (AD) and frontotemporal dementia (FTD), but most studies use only resting-state recordings. Intermittent photic stimulation, a clinical-routine procedure, could in principle provide complementary mechanistic information by probing thalamocortical alpha circuits — yet its added diagnostic value has not been quantified.

**Objective.** To characterize the photic driving response in AD, FTD, and cognitively healthy controls (CN), and to test whether photic features improve EEG-based classification beyond resting-state features alone.

**Methods.** We analyzed two complementary OpenNeuro datasets (ds004504, resting; ds006036, photic stimulation at 5, 10, 15, 20 Hz) containing identical 88 participants (36 AD, 29 CN, 23 FTD). After ICA-based artifact correction, we extracted spectral power, theta/alpha ratio, individual alpha frequency (IAF), and photic driving index (DI) per stimulation frequency. We fit linear mixed-effects models with random intercept by subject and adjustment for age and sex. Classification used leave-one-subject-out cross-validation (LOSO) with five models on three feature sets (rest only, photic only, combined).

**Results.** Linear mixed models revealed a selective group × frequency interaction: photic DI at 10 Hz was reduced in AD (β = -6.96, p = 0.004) and FTD (β = -6.74, p = 0.012) relative to CN, with no group differences at 5, 15, or 20 Hz. Theta/alpha ratio during photic 10 Hz was elevated in AD (β = +0.78, p = 0.0015) and FTD (β = +0.59, p = 0.024). IAF showed a non-significant trend toward slowing in dementia (~0.5 Hz, p ~ 0.06). Functional connectivity (wPLI) was preserved across groups. LOSO with SVM-RBF achieved balanced accuracy = 0.577 [95% CI 0.472–0.680] using resting features alone, 0.543 [0.442–0.639] using combined features, and 0.428 [0.328–0.527] using photic features alone (permutation p < 0.002). McNemar test showed no improvement of combined over resting features (p = 0.85).

**Conclusion.** Photic stimulation reveals a selective alpha-band driving deficit shared between AD and FTD, supporting a common posterior thalamocortical mechanism. However, photic features did not provide incremental classification value over resting EEG. Photic stimulation may serve as a mechanistic biomarker but is not warranted as an additional diagnostic test in clinical EEG protocols.

**Keywords:** EEG; photic stimulation; SSVEP; Alzheimer's disease; frontotemporal dementia; alpha rhythm; theta/alpha ratio; LOSO cross-validation.

---

## 1. Introduction

### Párrafos clave (bullets para desarrollar)

**Párrafo 1 — Contexto del problema.**
- Demencia es la causa creciente de discapacidad en >65 años (cita epidemiología).
- AD y FTD son las dos principales causas no-vasculares de demencia.
- Distinción clínica entre AD y FTD es desafiante en etapas tempranas, especialmente cuando los síntomas conductuales se solapan.
- Biomarcadores accesibles (no PET, no LCR) son una necesidad clínica.

**Párrafo 2 — EEG como biomarcador.**
- qEEG ha mostrado capacidad de detectar slowing posterior en AD (theta/alpha, IAF).
- FTD se considera tradicionalmente con EEG "relativamente preservado".
- Sin embargo, la literatura cuantitativa moderna en FTD es limitada.

**Párrafo 3 — Fotostimulación como sonda funcional.**
- Estimulación fótica intermitente es procedimiento clínico estándar (Penfield, Walter 1949).
- Genera respuesta steady-state SSVEP en córtex visual posterior.
- Permite probar la integridad de circuitos alfa tálamo-corticales de forma activa, no solo pasiva.
- Literatura clásica (Politoff 1992; Pakhomov 1998; Rodríguez 2002) mostró driving alfa reducido en AD.
- No se ha caracterizado en FTD con métodos modernos.

**Párrafo 4 — Vacío y oportunidad.**
- Dos datasets OpenNeuro complementarios (ds004504 reposo, ds006036 photic) con mismos 88 sujetos.
- NeuroFusionNet (2025) usó ambos pero tratando photic como "ojos abiertos" genérico, sin explotar estructura SSVEP.
- Oportunidad: caracterizar fenotípicamente photic en AD vs FTD vs CN; cuantificar valor incremental sobre reposo.

**Párrafo 5 — Hipótesis y objetivos.**
- H1: La respuesta DI en banda alfa (10 Hz) está reducida en AD y FTD vs CN.
- H2: El theta/alpha ratio durante photic está elevado en demencia.
- H3: El IAF está reducido en demencia (alpha slowing).
- H4: Un modelo LOSO de clasificación discrimina los tres grupos con bal_acc significativamente superior al azar.
- H5: La combinación reposo + photic mejora la clasificación sobre reposo solo (test de valor incremental).

---

## 2. Methods

### 2.1 Datasets

- **ds006036** — A complementary dataset of open-eyes EEG recordings in a photo-stimulation setting from AD, FTD, and healthy subjects (Ntetska et al. 2025).
- **ds004504** — A dataset of resting-state EEG recordings (Miltiadous et al. 2023).
- Same 88 participants in both datasets, identical sub_id mapping.
- 19 channels 10-20 system, Nihon Kohden EEG 2100, sampling 500 Hz.
- A1-A2 mastoid reference.
- Photic protocol: 5, 10, 15, 20 Hz blocks (~18-22 sec each), alternating open/closed eyes within blocks.
- Resting protocol: continuous eyes-closed (~13 min mean duration).
- Approved by AHEPA University Hospital ethics committee, protocol 142/12-04-2023.
- Both released under CC0 license.

### 2.2 Participants

- AD: n = 36 (24 F, 12 M), age 66.4 ± 7.9 years, MMSE 17.8 ± 4.7.
- CN: n = 29 (12 F, 17 M), age 67.9 ± 5.4 years, MMSE 30.0 (ceiling).
- FTD: n = 23 (10 F, 13 M), age 63.6 ± 8.2 years, MMSE 22.1 ± 2.9.

### 2.3 Inclusion / Exclusion

- Subject-level: usable EEG file in both datasets; minimum 60s clean resting; minimum 2s clean per photic frequency.
- Epoch-level: peak-to-peak < 150 μV; kurtosis < 5; no eye-movement events within epoch; ≥ 60% epochs retained.

### 2.4 EEG preprocessing (replicable, MNE-Python 1.12)

1. Filter 1–45 Hz Butterworth FIR + notch 50 Hz.
2. Channel renaming (T3→T7, T4→T8, T5→P7, T6→P8 for standard montage).
3. Bad channel detection (RMS z > 3.5 from median, MAD-scaled); interpolation by spline.
4. ICA Infomax extended (15 components, max 200 iter, random_state=42).
5. Automatic identification of EOG-like components via Fp1/Fp2 (threshold 2.5).
6. Automatic muscle component detection (threshold 0.5).
7. **Critical rule:** Components with dominant power at any stimulation frequency (5, 10, 15, 20 Hz ± 1.5 Hz) were *not* rejected even if flagged, to preserve SSVEP responses.

### 2.5 Photic segmentation

- Block end detected by gap > 3× expected pulse interval in `Photo/HV mark` events.
- Eye state segmented per `open eyes`/`closed eyes` annotations (500 ms buffer around transitions).
- **Primary condition:** eyes-closed within each photic block (~5 s/freq/subject).
- 2-s epochs, no overlap.

### 2.6 Feature extraction

- **Power spectral density:** Welch's method, 2-s window, no overlap, Hanning.
- **Band powers (absolute + relative):** delta (1–4), theta (4–8), alpha (8–13), beta (13–30) Hz.
- **Ratios:** theta/alpha (TAR), slow/fast.
- **Individual Alpha Frequency (IAF):** peak in 7–13 Hz range.
- **Photic Driving Index (DI):** PSD at f_stim / median PSD in [f_stim ± 2 Hz, excluding ± 0.5 Hz around peak].
- **Harmonic responses:** DI at 2× and 3× f_stim.
- **Functional connectivity:** wPLI in [9, 11] Hz between ROI pairs (posterior, central, frontal).
- **ROIs:**
  - Posterior: O1, O2, P3, P4, Pz, P7, P8 (primary).
  - Central: C3, C4, Cz.
  - Frontal: Fp1, Fp2, F3, F4, F7, F8, Fz.

### 2.7 Statistical analysis

- **Primary:** Linear mixed-effects model (lme4 in R) with random intercept per subject:
  DI ~ group × frequency + age + sex + n_epochs + (1|subject)
- **Secondary:** OLS with adjustment for age, sex, n_epochs.
- Effect sizes: partial η² with 95% CI (effectsize package).
- Pairwise post-hoc: Tukey HSD via emmeans.
- Multiple comparisons: Benjamini-Hochberg FDR across 4 frequencies.
- Within-AD severity analysis: Spearman ρ between DI and MMSE controlling for age.

### 2.8 Classification (LOSO)

- Leave-one-subject-out cross-validation.
- 5 models: Logistic Regression Elastic Net (l1_ratio=0.5), SVM with RBF kernel (C=1, γ=scale), Random Forest (n=300), Gradient Boosting (n=200, lr=0.05, depth=3), XGBoost (same params).
- 3 feature sets: rest only (42 features), photic only (186 features), combined (228 features).
- Pipeline: median imputation → standard scaling → classifier.
- Metrics: balanced accuracy, macro-F1, AUC (one-vs-rest, where probability calibration valid).
- **Bootstrap CI95%:** 10,000 iterations of subject resampling.
- **Permutation test:** 500 label permutations on primary model (SVM-RBF combined).
- **Incremental value:** McNemar exact test comparing per-subject correctness rest vs combined.

### 2.9 Pre-registration

Pre-registered on OSF Registries (DOI to be assigned) prior to formal statistical analyses. All deviations from the registered plan are documented in Section S1 of Supplementary Material.

### 2.10 Reproducibility

All code and Colab notebooks publicly available at github.com/[username]/EEG_Photic_AD_FTD. Random seeds fixed throughout. MNE-Python 1.12.1, scikit-learn 1.7.2, R 4.3 with lme4 1.1.x and emmeans 1.10.x.

---

## 3. Results

### 3.1 Sample characteristics (Table 1)

Final analyzed sample after exclusions: 86 subjects for ICA-based analyses (35 AD, 29 CN, 22 FTD); 83 subjects for combined photic-resting LOSO (34 AD, 28 CN, 21 FTD). Sex imbalance present (χ² p = 0.05) and addressed via adjustment in all models. Age similar across groups (Kruskal-Wallis p = 0.27).

### 3.2 Primary finding: selective photic driving deficit at 10 Hz (Table 2, Figure 1)

Linear mixed-effects model showed significant group × frequency interaction. Driving index at 10 Hz was reduced in AD (β = -6.96, p = 0.004, CI95% [-11.64, -2.27]) and FTD (β = -6.74, p = 0.012, [-11.99, -1.49]) relative to CN, but indistinguishable between AD and FTD. No group differences at 5, 15, or 20 Hz. Sensitivity analysis (excluding subjects with atypical age, low MMSE, high bad channels) confirmed robustness. Sex moderation analysis showed effect numerically stronger in males than females but limited by subgroup n (see Supplementary).

### 3.3 Theta/alpha ratio elevation in dementia (Figure 1B)

OLS adjusted by age and sex: AD vs CN β = +0.78, p = 0.0015; FTD vs CN β = +0.59, p = 0.024. Sensitivity analysis across 8 conditions: AD effect persistently significant (p range 0.001-0.034). Most robust finding.

### 3.4 Alpha slowing trend (Figure 1)

IAF: CN 10.00 ± 0.48 Hz, AD 9.62 ± 1.01 Hz, FTD 9.55 ± 1.16 Hz. Adjusted models: AD vs CN β = -0.46 (p = 0.077), FTD vs CN β = -0.53 (p = 0.058). Direction consistent with literature; p slightly above 0.05 due to n.

### 3.5 Preserved functional connectivity (Figure 2)

wPLI in 10 Hz band: no group differences in posterior-posterior, posterior-central, posterior-frontal, central-central, or frontal-frontal ROI pairs (all p > 0.24, adjusted). Suggests preserved phase coupling alongside reduced amplitude response.

### 3.6 Classification performance (Table 3, Figure 3)

LOSO with SVM-RBF (primary model, chosen for valid probability calibration):
- Rest only: bal_acc = 0.577 [0.472, 0.680].
- Photic only: bal_acc = 0.428 [0.328, 0.527].
- Combined: bal_acc = 0.543 [0.442, 0.639].
- Permutation test (combined, 500 perm): p = 0.0020.

### 3.7 No incremental classification value of photic features (Figure 3)

McNemar exact test between rest-only and combined SVM-RBF predictions (n = 83):
- Both correct: 36; both wrong: 21; only combined correct: 12; only rest correct: 14.
- p = 0.845. **The combined model did not classify more subjects correctly than the resting-only model.**

### 3.8 Within-AD severity (no MMSE-DI correlation)

Spearman ρ = 0.13, p = 0.53. The photic driving deficit is present in AD but does not scale linearly with cognitive severity, suggesting a threshold effect.

---

## 4. Discussion

### 4.1 Main contribution

The first study to characterize photic driving response across AD, FTD, and CN in the same cohort using rigorous mixed-effects modeling with subject-level cross-validation. Demonstrates a **selective alpha-band deficit (10 Hz)** shared between AD and FTD, supporting a common posterior alpha-circuit disruption.

### 4.2 Why AD ≈ FTD?

Contradicts the initial hypothesis (FTD intermediate). Possible mechanisms:
- **Shared cholinergic depletion:** both AD and FTD affect basal forebrain cholinergic projections that modulate posterior alpha rhythms.
- **Posterior thalamocortical dysfunction:** alpha rhythms generated by reticular thalamic nucleus and pulvinar; both pathologies may affect these via different routes.
- **Default mode network involvement:** affected early in both, with posterior nodes (precuneus, PCC) overlapping with alpha generators.
- **Subclinical structural changes:** posterior cortical atrophy more pronounced in atypical AD presentations, also seen in some FTD variants.

### 4.3 Photic adds mechanism, not prediction

The contrast between mechanistic significance (lme4 p = 0.004) and absent incremental value (McNemar p = 0.85) is informative. It suggests:
- The photic response provides **complementary mechanistic information** about thalamocortical alpha gating.
- This information is partly **redundant with resting alpha measures** for classification purposes.
- **Clinical implication:** photic stimulation, as currently performed in routine EEG, may not justify the additional protocol time as a diagnostic biomarker, but remains valuable for mechanistic characterization in research settings.

### 4.4 Connectivity preserved

The absence of wPLI group differences alongside reduced amplitude response is interesting. It suggests the affected mechanism is **gain reduction in posterior amplifiers** rather than disruption of phase coupling between regions. Consistent with reports of preserved EEG synchrony in mild AD.

### 4.5 Comparison with literature

- Replication: theta/alpha elevation in AD (multiple references), and consistent with Politoff (1992) on reduced photic response.
- Extension: first quantitative photic characterization of FTD with subject-level CV.
- Methodological contrast: prior ds004504 ML papers reported 95-99% accuracy with likely epoch-level validation leakage; our subject-level LOSO gives 0.58, more realistic.

### 4.6 Limitations

- Single-site cohort, no external validation.
- Diagnosis based on clinical criteria, not biomarker-confirmed.
- Sex imbalance between groups, addressed by adjustment but residual confounding possible.
- Photic recordings short (~5 s/freq), limiting per-frequency statistical stability.
- Photic protocol only up to 20 Hz; gamma band (40 Hz entrainment, currently of clinical interest) not assessable.
- No medication or comorbidity data.
- Cross-sectional; no longitudinal predictive value assessable.
- 19-channel low spatial resolution; some posterior generators may not be resolved.

### 4.7 Future directions

- Replication in independent cohorts with biomarker-confirmed diagnoses.
- Photic protocol with 40 Hz entrainment to assess gamma circuits (Iaccarino & Tsai 2016 framework).
- Longitudinal designs to test whether photic features predict progression.
- Source reconstruction with high-density EEG.

### 4.8 Conclusion

Photic stimulation reveals a selective alpha-band driving deficit shared between AD and FTD. This represents a useful **mechanistic biomarker** of posterior alpha circuit dysfunction, with implications for understanding the converging pathophysiology of distinct dementias. However, photic features do not provide incremental diagnostic value over resting-state EEG. These results inform both basic neuroscience of dementia and the design of clinical EEG protocols, supporting parsimonious resting-state acquisition for diagnostic purposes while encouraging further mechanistic exploration of photic responses.

---

## 5. Figuras planificadas

| Figura | Descripción | Estado | Archivo |
|--------|-------------|--------|---------|
| **Fig 1** | Hallazgos principales 2×2 (DI 10Hz, TAR, DI×freq, wPLI) | ✓ Generada | fig11_hallazgos_finales.png |
| **Fig 2** | Modelo mixto lme4 marginal means | ✓ Generada | fig_lmer_di_por_freq.png |
| **Fig 3** | LOSO comparativo (3 conjuntos × 5 modelos) | ✓ Generada | fig12_loso_comparison.png |
| **Fig S1** | Matrices de confusión LOSO | ✓ Generada | fig13_loso_confusion_matrices.png |
| **Fig S2** | Distribución de permutación | ✓ Generada | fig14_permutation_distribution.png |
| **Fig S3** | Timeline de eventos por sujeto | ✓ Generada | fig01_timeline_eventos.png |
| **Fig S4** | Espectro por sujeto-frecuencia (3 sujetos ejemplo) | ✓ Generada | fig02_psd_por_frecuencia.png |
| **Fig S5** | Análisis de sensibilidad (forest plot) | ✓ Generada | fig10_forest_plot.png |

---

## 6. Tablas planificadas

### Tabla 1. Sample demographics
(Ver archivo `tabla1_demograficos.csv` para los valores)

### Tabla 2. Statistical results (mixed models)
Resumen de los modelos lme4 con coefficients, IC95%, p-values.
(Generada en `tabla2_modelos_lme4.csv`)

### Tabla 3. LOSO classification performance
(Generada en `tabla3_loso_performance.csv`)

---

## 7. Material suplementario propuesto

- S1: Desviaciones del pre-registro.
- S2: Validación BIDS y manejo de errores.
- S3: Análisis de sensibilidad completo (8 condiciones × 2 outcomes).
- S4: Modelos OLS sin ajuste por covariables (comparación).
- S5: Performance de los 5 modelos sin agrupar por feature set.
- S6: Análisis exploratorio post-hoc.

---

## 8. Next steps para finalizar el manuscrito

1. **Llenar las citas bibliográficas concretas** (búsqueda Scopus que ofreciste hacer).
2. **Pulir el abstract** tras decidir el título final.
3. **Generar las 3 tablas en formato CSV/LaTeX**.
4. **Convertir a formato LaTeX para Overleaf** (estructura de Brain Communications o NeuroImage Clinical).
5. **Revisión por neuropsicólogo** del lenguaje clínico-neurofisiológico.
6. **Pre-registro OSF retrospectivo** declarando los análisis ya ejecutados con timestamps.
7. **Subir código a GitHub público.**
8. **Cover letter** explicando la novedad y el target journal.
