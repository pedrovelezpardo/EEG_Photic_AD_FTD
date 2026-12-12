# Photic driving at 10 Hz in Alzheimer's disease and frontotemporal dementia and its overlap with endogenous alpha activity

This repository holds the analysis code, the subject-level features and the outputs of every analysis for the manuscript with this title, submitted for publication in December 2026. The authors are Pedro Velez-Pardo, Ricardo Montoya Monsalve, Daniel Vasquez, Sofía Campuzano Cortina and Eduardo Montoya Guevara (Universidad CES and Grupo de Neurociencias de Antioquia, Universidad de Antioquia, Medellín, Colombia).

Correspondence: `pvelez@ces.edu.co`

## Data

The study is a secondary analysis of two EEG datasets from the same cohort, released on OpenNeuro under a CC0 license.

| Dataset | Version | Recordings | Size | Link |
|---|---|---|---|---|
| ds006036 | 1.1.0 | EEG during photic stimulation at 5, 10, 15 and 20 Hz | 1,092 MB | https://doi.org/10.18112/openneuro.ds006036.v1.1.0 |
| ds004504 | 1.0.9 | Resting-state EEG with eyes closed | 2,830 MB | https://openneuro.org/datasets/ds004504/versions/1.0.9 |

The raw recordings are not copied here. `download/download_openneuro.py` downloads these versions into `data/openneuro/` and checks each file against the identifier that OpenNeuro publishes for it, which is the SHA-256 for recordings stored with git-annex and the git blob hash for small files. The preprocessed files distributed with ds006036 (`derivatives/eeglab`, 1,072 MB) are needed only for one sensitivity analysis.

Version 1.1.0 of ds006036 corrected the file names of the photic recordings. Traced by the content of their signal files, 85 of the 88 recordings of version 1.1.0 are identical to a recording of version 1.0.7, and 83 of those 85 carry a different participant identifier in the two versions, always within the same diagnostic group. The other three recordings are new in version 1.1.0. The folder `relabeling/` documents this comparison. Every result in this repository uses version 1.1.0.

## Repository structure

```
├── code/                     Preprocessing and feature functions of the original pipeline, imported by reanalysis/
│   ├── pipeline_photic.py
│   └── pipeline_resting_loso.py
├── download/
│   └── download_openneuro.py Downloads ds006036 1.1.0 and ds004504 1.0.9 and verifies every file
├── openneuro_listings/       File lists of each dataset version, saved from the OpenNeuro API on 10-12-2026
├── relabeling/               Comparison of ds006036 versions 1.0.7 and 1.1.0
│   ├── 02_reetiquetado_ds006036.py
│   ├── salida_02_reetiquetado_ds006036.txt
│   ├── mapa_ds006036_v1.0.7_a_v1.1.0.csv   Recording-by-recording map between the two versions
│   └── inputs_v1/            Features of the original analysis, computed with the file names of version 1.0.7
├── reanalysis/               Scripts of the analysis and correr_todo.sh, which runs them in order
│   ├── derivados/            Subject-level features, one CSV per preprocessing variant, and the spectra of clean epochs
│   ├── resultados/           Outputs of every analysis (CSV tables, console logs salida_*.txt, numbers and tables
│   │                         of the manuscript in cifras_manuscrito.csv, tablas_manuscrito.md and tablas_suplemento.md)
│   ├── figuras/              Figures 1 to 5 of the manuscript (PDF) with PNG previews
│   └── kit/                  Frozen copy of the module that sets the style of the figures
├── CITATION.cff
├── LICENSE
├── MANIFEST.tsv              Size and SHA-256 of every file in the repository
└── requirements.txt
```

## Reproducing the results

The analysis used Python 3.11.4 with the packages in `requirements.txt` and R 4.6.1 with lme4 2.0.6, lmerTest 3.2.1, emmeans 2.0.4, nlme 3.1.169, glmmTMB 1.1.15.2, clubSandwich 0.7.0, quantreg 6.1, DHARMa 0.5.1, effectsize 1.0.3, car 3.1.5, sandwich 3.1.3, lmtest 0.9.40, dplyr 1.2.1 and tidyr 1.3.2. Random seeds are fixed, except in the elastic-net logistic regression (see below).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python download/download_openneuro.py ds006036
python download/download_openneuro.py ds004504
python download/download_openneuro.py ds006036_derivatives
bash reanalysis/correr_todo.sh
```

`correr_todo.sh` runs nine steps and writes the console output of each one to `reanalysis/resultados/salida_<script>.txt`. A number after the command starts at that step.

| Step | Script | What it does | Reads |
|---|---|---|---|
| 1 | `01_procesar_eeg.py fotica` | Preprocesses ds006036 with the original pipeline, which keeps independent components peaking within 1.5 Hz of a stimulation frequency, and also without that rule, without ICA and with the sensitivity settings of the analysis plan. Computes the driving index in each stimulation block and in the eyes-closed periods without stimulation. | raw ds006036 |
| 2 | `01_procesar_eeg.py reposo` | Resting-state features and the same index in ds004504 | raw ds004504 |
| 3 | `01_procesar_eeg.py derivados` | Block features on the preprocessed files distributed with ds006036 | ds006036 raw and derivatives |
| 4 | `06_marcadores_ojos.py` | Eye-state markers and duration of the stimulation blocks | ds006036 events |
| 5 | `05_fiabilidad.py` | Split-half reliability and variance components of the index | `derivados/` |
| 6 | `03_modelos.R` | Mixed models, their assumptions, alternative estimators, sensitivity analyses, the control for endogenous alpha activity and the exploratory analysis by sex | `derivados/` |
| 7 | `04_clasificacion.py` | Leave-one-subject-out classification with five models, McNemar test and permutation tests | `derivados/` |
| 8 | `07_figuras.py` | Figures 1 to 5 from participant-level data and the outputs of steps 5 to 7 | `derivados/`, `resultados/` |
| 9 | `08_cifras_tablas.py` | Numbers and tables of the manuscript and its supplement | `derivados/`, `resultados/`, `participants.tsv` |

Steps 5 to 8 run on the files included here. To repeat steps 4 to 9 without the recordings, a light download of 1.6 MB brings `participants.tsv` and the event files.

```bash
python download/download_openneuro.py ds006036 --light
bash reanalysis/correr_todo.sh 4
```

On 11-12-2026 a copy of this repository ran the nine steps in 15 minutes on a Mac with an Apple M5 Pro chip (macOS 27), with the data downloaded and checked by `download/download_openneuro.py` and `N_PERM=20`. With the default 500 permutations, step 7 took about one hour in the original run. Every file in `reanalysis/derivados/`, `reanalysis/resultados/` and `reanalysis/figuras/` came out identical to the one here, except the outputs of the permutation tests and the AUC of the elastic-net logistic regression. PDF files differed only in their creation date and console logs only in run times, paths and progress lines. The elastic-net model uses the `saga` solver of scikit-learn without a fixed `random_state`, so its predicted probabilities change slightly between runs (by up to 6 × 10⁻⁴ in a test of ten folds) while its predicted classes stay the same. In that run, the upper limit of the 95% confidence interval of its AUC with photic features was 0.652 instead of 0.653.

Notes on the code.

- Comments and console messages are in Spanish.
- Labels B1 and B2 in comments, console logs and file names (for example `reanalysis/resultados/B1_modelos.csv`) mark analyses added in version 2.0.0. B1 is the control for endogenous alpha activity, and B2 the preprocessing without ICA or without the rule that keeps components near the stimulation frequencies.
- On macOS, xgboost needs the OpenMP library (libomp). `correr_todo.sh` points it to the copy shipped with scikit-learn through `DYLD_LIBRARY_PATH`, so libomp does not have to be installed with Homebrew. On Linux this is not needed.
- The permutation tests of step 7 use 500 label permutations, the default. The environment variables `N_PERM`, `N_PERM_H5` and `N_BOOT` lower the number of permutations and bootstrap resamples for a quick check of the code.
- `code/pipeline_resting_loso.py` is kept because step 2 imports its preprocessing and feature functions. Its classification step computed the multiclass AUC of XGBoost with the probability columns in a different class order from the labels. `reanalysis/04_clasificacion.py` replaces that step and uses the same class order for both. `code/pipeline_photic.py` also computes the weighted phase lag index, which this version does not use.
- Absolute paths in the console logs were shortened to paths relative to the repository root. The logs `salida_01_*_lote*.txt` come from the original run, which processed the recordings in batches.

## Version history

**2.0.0** (December 2026). Reanalysis from the raw recordings of ds006036 1.1.0 and ds004504 1.0.9 for the manuscript submitted in December 2026. It replaces all derived data, results and figures of version 1.0.

**1.0** (May to July 2026, tag `v1.0-submission`). Companion of the 2026 preprint "Selective 10-Hz photic driving deficit shared between Alzheimer's and frontotemporal dementia". It used the file names of ds006036 version 1.0.7. Of the 86 photic recordings it analyzed, 81 carried the identifier of another participant of the same diagnostic group, and with it that person's age, sex, MMSE score and resting recording, 2 carried their own, and 3 are no longer part of the dataset (`relabeling/mapa_ds006036_v1.0.7_a_v1.1.0.csv`). Its figures came from `code/generate_figures.py`, which did not read the analysis outputs. It simulated the participant-level points from the group means and standard deviations, used values typed into the script for the reliability and epoch panels, and drew the permutation distribution from a normal curve. Version 1.0 remains at its tag for reference and should not be used for new analyses.

## Citation

Please cite the article once it is published. Until then, cite this repository with the metadata in `CITATION.cff`. An earlier version of the work was posted as a preprint on medRxiv (https://doi.org/10.64898/2026.07.23.26358714) and SSRN (https://doi.org/10.2139/ssrn.7271529). The dataset authors ask that ds006036 be cited together with its data descriptor (https://doi.org/10.3390/data10050064) and ds004504 with its data descriptor (https://doi.org/10.3390/data8060095) and the first study that used it (https://doi.org/10.1109/ACCESS.2023.3294618).

## License

The code is released under the MIT license (`LICENSE`). The subject-level features, analysis outputs and figures are released under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The OpenNeuro datasets keep their CC0 license.

## Resumen en español

Este repositorio contiene el código, las características por participante y las salidas de todos los análisis del manuscrito «Photic driving at 10 Hz in Alzheimer's disease and frontotemporal dementia and its overlap with endogenous alpha activity», enviado a publicación en diciembre de 2026. Usa ds006036 versión 1.1.0 y ds004504 versión 1.0.9 de OpenNeuro (CC0), que `download/download_openneuro.py` baja y verifica archivo por archivo. `bash reanalysis/correr_todo.sh` corre el análisis completo, de los registros crudos a las cifras, tablas y figuras del manuscrito. Con la descarga ligera (`--light`) y `bash reanalysis/correr_todo.sh 4` basta con las características que trae el repositorio. Los comentarios de los scripts están en español. La versión 1.0 (etiqueta `v1.0-submission`) acompañó el preprint de 2026, usó los nombres de archivo de ds006036 1.0.7 y figuras simuladas, y quedó reemplazada por esta.
