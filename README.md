# Selective 10-Hz photic driving deficit shared between Alzheimer's and frontotemporal dementia

Companion repository for the manuscript:

> **Selective 10-Hz photic driving deficit shared between Alzheimer's and frontotemporal dementia.**
> Velez-Pardo P, Montoya Monsalve R, Vasquez D, Campuzano Cortina S, Montoya Guevara E.
> Universidad CES / Grupo de Neurociencias de Antioquia (GNA), Universidad de Antioquia. 2026.

Correspondence: `pvelez@ces.edu.co`

---

## What this repository contains

This is an analysis-only repository. The raw EEG data are hosted on OpenNeuro under CC0:

- Resting-state EEG: [OpenNeuro `ds004504`](https://openneuro.org/datasets/ds004504)
- Photic stimulation EEG: [OpenNeuro `ds006036`](https://openneuro.org/datasets/ds006036)

We provide the derived data (subject-level feature matrices), analysis code, statistical outputs, and figures required to reproduce every result in the manuscript.

## Repository structure

```
├── manuscript/                     Final PDF
├── code/                                     Python + R analysis scripts
│   ├── pipeline_photic.py                        Standalone script: preprocessing + DI + wPLI
│   ├── pipeline_resting_loso.py                  Standalone script: resting + LOSO ML
│   ├── EEG_Photic_AD_FTD_Pipeline.ipynb          Original Colab notebook (photic)
│   ├── Reanalisis_Montoya.ipynb                  Resting IAF/TAR + reliability re-analysis
│   ├── analysis_lme4.R                           R script: mixed-effects models (lme4)
│   ├── tost_wpli.py                              TOST equivalence for wPLI
│   ├── sensitivity_di.py                         Log/winsor/rank robustness for DI
│   ├── lmm_sensitivity.py                        LMM under 3 transforms
│   └── generate_figures.py                       Regenerates all 5 publication figures
├── data_derived/                   Subject-level feature matrices
│   ├── features_merged.csv                Merged photic + resting (n=83, 239 cols)
│   ├── features_resting.csv               Resting-only features
│   ├── wpli_10Hz.csv                      wPLI @ 10 Hz per ROI pair (n=59)
│   ├── loso_results.csv                   LOSO classification results
│   └── loso_bootstrap_ci.csv              Bootstrap 95% CI (10,000 iter)
├── figures/                        Publication figures (PNG + PDF + TIFF)
├── results/                        Statistical outputs
│   ├── supplementary_table_S3_sensitivity_di.csv       Robustness of DI @ 10 Hz
│   ├── supplementary_table_S3_ranks.csv                Kruskal-Wallis post-hocs
│   ├── supplementary_table_S4_wpli_tost.csv            TOST equivalence for wPLI
│   ├── reliability_by_freq.csv                         Split-half ICC across freqs
│   └── IAF_TAR_resting_vs_photic.csv                   Resting vs photic estimates
├── requirements.txt                Python dependencies
├── LICENSE                         MIT
└── README.md
```

## Reproducing the results

### 1. Download raw data

```bash
# OpenNeuro CLI or manual download
openneuro-cli download ds004504
openneuro-cli download ds006036
```

Cross-subject matching is by BIDS participant identifier (`sub-XXX`).

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

Main dependencies: `mne==1.12.1`, `scikit-learn==1.7.2`, `scipy==1.13`, `statsmodels==0.14`, `pandas`, `numpy`, `matplotlib`.

### 3. Run the pipeline

The two Colab notebooks (`EEG_Photic_AD_FTD_Pipeline.ipynb`, `EEG_Resting_LOSO_Pipeline.ipynb`) are the primary entry points. They produce `features_merged.csv`, `features_resting.csv`, and `wpli_10Hz.csv`.

For statistical modeling (R):

```r
source("code/analysis_lme4.R")
```

### 4. Robustness analyses (Python)

```bash
python code/tost_wpli.py           # TOST for wPLI, per-pair
python code/sensitivity_di.py      # DI @ 10 Hz: log, winsor, rank-based
python code/lmm_sensitivity.py     # LMM under 3 transforms, marginal @ 10 Hz
```

### 5. Regenerate figures

```bash
python code/generate_figures.py
```

## Key results

Full details in the manuscript. Highlights:

- **DI @ 10 Hz**: reduced ~50% in both AD (β = -6.96, p = 0.004) and FTD (β = -6.74, p = 0.012). Effect robust across log, winsor, and rank-based transforms (all p < 0.05).
- **Resting IAF slowing**: AD Δ = -1.54 Hz (p < 0.001); FTD Δ = -0.69 Hz (p = 0.11).
- **Resting TAR**: 6.1-fold elevation in AD, 3.3-fold in FTD.
- **wPLI**: no group differences but **equivalence not established** (TOST p ≥ 0.16); analysis underpowered for FTD (n = 13).
- **DI split-half reliability @ 10 Hz**: ICC = 0.06 (Fisher-z 95% CI [-0.56, +0.64]).
- **LOSO SVM-RBF**: 0.577 (resting) vs 0.543 (combined). McNemar p = 0.85: photic adds no diagnostic value.
- **AD ≈ FTD** confirmed via TOST equivalence (p = 0.027, margin ±4 DI units).

## Citation

If you use this code or derived data, please cite the manuscript (details will be added upon acceptance).

## License

Code: MIT. Derived data files: CC-BY 4.0. Raw EEG datasets follow their OpenNeuro CC0 license.
