# Código del proyecto EEG_Photic_AD_FTD

## Pipeline para Google Colab (RECOMENDADO)

### `EEG_Photic_AD_FTD_Pipeline.ipynb`
**Notebook completo listo para Colab.** Hace TODO el procesamiento:
1. Monta tu Google Drive
2. Descarga los 88 sujetos desde OpenNeuro
3. Pipeline EEG con ICA
4. Conectividad wPLI
5. Modelos estadísticos ajustados
6. Figuras de publicación

**Cómo usarlo:**
1. Abre [Google Colab](https://colab.research.google.com).
2. Archivo → Subir notebook → selecciona este `.ipynb`.
3. Entorno de ejecución → Cambiar tipo → **T4 GPU**.
4. Ejecutar todas las celdas (Ctrl+F9 o "Entorno de ejecución → Ejecutar todo").
5. Los resultados quedan en `Drive/MyDrive/EEG_Photic_AD_FTD/`.

**Tiempo total:** 25-35 minutos.

## Análisis estadístico avanzado en R

### `analysis_lme4.R`
**Script R para los modelos mixtos formales.** Es el que esperan revisores de revistas clínicas/neuropsicológicas.

**Qué hace:**
- Modelo lineal con ajuste por edad, sexo y duración limpia (OLS).
- Modelo mixto con random intercept por sujeto (lme4) sobre las 4 frecuencias en formato long.
- Post-hoc Tukey HSD y emmeans.
- Effect sizes (η² parcial con IC95%).
- Análisis de asociación MMSE × DI dentro de AD.
- Conectividad wPLI si está disponible.
- Figura `fig_lmer_di_por_freq.png` con líneas de medias marginales.

**Cómo usarlo:**
1. Asegúrate de tener R 4.0+ instalado y RStudio.
2. Edita la ruta `INPUT` y `OUTPUT` al inicio del script.
3. Si es la primera vez: descomenta el `install.packages(...)`.
4. Source el archivo: `source("analysis_lme4.R")` o ejecuta paso a paso.

**Paquetes que requiere:** lme4, lmerTest, emmeans, effectsize, ggplot2, dplyr, tidyr, broom.mixed, performance.

## Scripts auxiliares (corridos en el sandbox)

- `pilot_3_sujetos.py` — Piloto inicial con 3 sujetos (referencia).
- `process_valid.py` — Pipeline minimal sin ICA (corrido en sandbox sobre 76 sujetos).
- `stats_models.py` — Análisis estadístico Python con statsmodels.
- `plot_results.py` — Figuras boxplot por grupo.
- `final_plots.py` — Figuras de hallazgos principales y forest plot.

Estos scripts ya corrieron en el sandbox y produjeron los resultados intermedios. Los conservamos como respaldo y para auditoría. **El flujo definitivo es Colab + R.**

## Próximos pasos (no incluidos aún)

1. **Validación predictiva LOSO** con elastic net, SVM, random forest. Necesita notebook adicional.
2. **Sumar dataset de reposo (ds004504)** para análisis de valor incremental.
3. **Análisis de sensibilidad completo** (épocas 1s/4s, CAR vs A1-A2, sin outliers de edad).
4. **Deep learning exploratorio** (EEGNet) — solo si se decide incluir.

Pídeme cualquiera de estos cuando estés listo.
