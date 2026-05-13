# Proyecto EEG — Respuesta fótica en Alzheimer, FTD y Controles

**Investigadores:** Pedro Velez Pardo + 2 co-investigadores + 1 neuropsicólogo (Universidad CES).

## Estado: Análisis ejecutado, manuscrito en borrador

Pipeline EEG con ICA aplicado sobre 86 sujetos (de 88). LOSO con 5 modelos × 3 feature sets sobre 83 sujetos con ambas condiciones. Modelos lineales mixtos en R con lme4. Bootstrap 10K, permutación 500, McNemar.

## Hallazgos en una página

**1. Resultado principal neurofisiológico.** Déficit selectivo del driving response en banda alfa (10 Hz) compartido por AD y FTD. Modelo mixto lme4 con interacción grupo × frecuencia significativa: AD × 10 Hz β = -6.96, p = 0.004; FTD × 10 Hz β = -6.74, p = 0.012. No hay diferencia entre grupos en 5, 15 o 20 Hz. **AD ≈ FTD.**

**2. Resultado robusto secundario.** Theta/alpha ratio elevado durante PHOTO 10 Hz: AD vs CN p = 0.0015 ★★, FTD vs CN p = 0.024 ★. Sobrevive todas las pruebas de sensibilidad.

**3. Tendencia.** IAF reducida ~0.5 Hz en demencia (alpha slowing): AD vs CN p = 0.077, FTD vs CN p = 0.058.

**4. Hallazgo nulo informativo.** Sin diferencias en wPLI (conectividad de fase) entre grupos. La amplitud está afectada, no el acoplamiento.

**5. Predicción.** LOSO SVM-RBF balanced accuracy = 0.577 [0.472, 0.680] con reposo solo, 0.543 [0.442, 0.639] combinado, permutación p = 0.0020. **McNemar p = 0.85: el photic NO añade valor predictivo sobre reposo.** Contraintuitivo pero honesto.

**6. Sin asociación DI ~ MMSE dentro de AD** (ρ = 0.13, p = 0.53). Efecto umbral, no dosis-respuesta.

## Framing del manuscrito

> Photic stimulation reveals a selective alpha-band driving deficit shared between Alzheimer's and frontotemporal dementia, but does NOT improve EEG-based classification beyond resting-state alone — suggesting it captures complementary mechanistic information rather than additional diagnostic signal.

## Mapa de archivos

```
EEG_Photic_AD_FTD/
├── README.md                          ← este archivo
├── RESUMEN_EJECUTIVO.md                ← una página para llevar al equipo
├── INSTRUCCIONES_PASO_A_PASO.md        ← cómo correr los notebooks (referencia)
│
├── protocolo/
│   ├── 02_preguntas_hipotesis.md       ← preguntas e hipótesis formales (H1-H6)
│   ├── 03_protocolo_metodologico.md    ← diseño, criterios I/E, audit, sensibilidad
│   ├── 04_pipeline_eeg.md              ← pipeline EEG detallado
│   └── 05_preregistro_OSF.md           ← ★ documento listo para subir a OSF
│
├── auditoria/
│   ├── 01_auditoria_datasets.md        ← descriptor vs realidad
│   ├── 02_resultados_intermedios.md    ← análisis pre-ICA (n=76)
│   ├── 03_resultados_finales_ICA.md    ← análisis final con ICA (n=86)
│   ├── 04_analisis_sensibilidad.md     ← robustez a 8 condiciones
│   └── 05_resultados_LOSO_completos.md ← ★ resultados ML + interpretación honesta
│
├── literatura/
│   └── 00_mapa_literatura.md            ← qué se ha publicado, hueco identificado
│
├── manuscrito/
│   ├── 00_esqueleto_manuscrito.md      ← ★ borrador completo del paper
│   ├── tabla1_demograficos.csv         ← Tabla 1 del paper
│   ├── tabla2_modelos_lme4.csv         ← Tabla 2 del paper
│   ├── tabla3_loso_performance.csv     ← Tabla 3 del paper
│   └── notas_tablas.md
│
├── codigo/
│   ├── EEG_Photic_AD_FTD_Pipeline.ipynb     ← notebook Colab Python (ICA + features)
│   ├── EEG_Resting_LOSO_Pipeline.ipynb      ← notebook Colab Python (reposo + LOSO)
│   ├── analysis_lme4_R.ipynb                ← notebook Colab R (lme4)
│   ├── analysis_lme4.R                      ← script R standalone
│   ├── README_codigo.md
│   └── QUICK_START.md
│
├── datos/
│   ├── features_valid.csv               ← features preliminares (sin ICA, n=76)
│   └── stats_di_por_freq.csv
│
├── eeg_photic_results/                  ← outputs del notebook Python 1 (ICA)
│   ├── datos/features_ica.csv
│   ├── datos/wpli_10Hz.csv
│   ├── modelos/di_por_freq_ajustado.csv
│   ├── modelos/permutation_test.csv    ← (generado en sandbox)
│   ├── modelos/mcnemar_incremental.csv ← (generado en sandbox)
│   └── figuras/fig01_hallazgos_principales.png
│
├── analysis_lme4_R/                     ← outputs del notebook R
│   ├── lm_di_10Hz_results.csv
│   ├── lm_tar_results.csv
│   ├── lmer_di_all_freqs_results.csv
│   └── fig_lmer_di_por_freq.png
│
├── features_resting.csv                 ← features de reposo (notebook 2)
├── features_merged.csv                  ← matriz fusionada (83 sujetos)
├── loso_results.csv                     ← resultados LOSO crudos
├── loso_bootstrap_ci.csv                ← CI95% bootstrap 10K
│
└── figuras/
    ├── fig01-fig07                      ← exploratorias / preliminares
    ├── fig08_hallazgos_principales.png  ← con n=76 sin ICA
    ├── fig09_di_por_freq_ajustado.png
    ├── fig10_forest_plot.png
    ├── fig11_hallazgos_finales.png      ← ★ panel 2×2 con n=86 ICA
    ├── fig12_loso_comparison.png        ← ★ barplot 15 modelos
    ├── fig13_loso_confusion_matrices.png ← ★ matrices confusión SVM-RBF
    └── fig14_permutation_distribution.png ← ★ distribución permutación
```

## Próximos pasos prácticos

| # | Tarea | Quién | Tiempo estimado |
|---|-------|-------|-----------------|
| 1 | Búsqueda Scopus para introducción (citas concretas) | Pedro / equipo | 1-2 horas |
| 2 | Revisión clínica del manuscrito con neuropsicólogo | Neuropsicólogo | 1 reunión |
| 3 | Subir pre-registro retrospectivo a OSF Registries | Pedro | 30 min |
| 4 | Subir código a GitHub público | Pedro | 30 min |
| 5 | Convertir esqueleto Markdown → LaTeX (Overleaf) | Pedro | 2-3 horas |
| 6 | Llenar Introducción con citas | Pedro | 1 día |
| 7 | Pulir Discusión con neuropsicólogo | Equipo | 1 reunión |
| 8 | Construir versiones LaTeX de las 3 tablas | Pedro | 30 min |
| 9 | Cover letter para revista objetivo | Pedro | 1 hora |
| 10 | Submission | Pedro | — |

**Revista objetivo recomendada (primera elección):** Clinical Neurophysiology o NeuroImage: Clinical.
**Backup:** Brain Communications, Frontiers in Aging Neuroscience.
