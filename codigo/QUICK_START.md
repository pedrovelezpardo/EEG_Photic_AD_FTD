# Quick Start — Cómo correr el análisis completo

## Opción A: Todo en Colab (más fácil)

1. Sube `EEG_Photic_AD_FTD_Pipeline.ipynb` a Google Colab.
2. Habilita T4 GPU.
3. Corre todo (~30 min).
4. Resultados en `Drive/EEG_Photic_AD_FTD/`.

## Opción B: Pipeline en Colab + Estadística en R local

1. Corre el notebook hasta el paso 7 (genera `features_ica.csv` y `wpli_10Hz.csv`).
2. Descarga ambos CSVs.
3. Abre RStudio y corre `analysis_lme4.R` apuntando a los CSVs descargados.
4. Resultados en tu carpeta local.

## Si tu Colab se desconecta

El notebook está diseñado para REANUDAR:
- La descarga verifica integridad y solo baja archivos faltantes.
- Si el ICA se interrumpe, los sujetos ya procesados están en memoria; puedes guardar `df_features` manualmente y continuar.

## Si hay errores

Errores típicos y soluciones:
- **"out of memory"** durante ICA: reduce `n_components=15` a `n_components=10` en la celda 6.
- **Colab agota tiempo**: divide el bucle del paso 6 en dos celdas (sujetos 1-44 y 45-88).
- **Drive no monta**: cierra y reabre el notebook, vuelve a montar.
