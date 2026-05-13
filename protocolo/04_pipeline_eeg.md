# Paso 4 — Pipeline EEG detallado

Este documento describe **paso a paso** lo que el código hace con cada archivo de EEG, desde que se carga el `.set` hasta que se producen las features que entran a los modelos estadísticos. Stack principal: **MNE-Python 1.7+**, **NumPy**, **SciPy**, **mne-connectivity** para wPLI. Procesamiento en CPU; las GPUs (Colab T4) se reservan para el componente de ML.

---

## Etapa A. Carga e inspección inicial

### A.1 Carga de archivos
- Función: `mne.io.read_raw_eeglab(path, preload=True)`.
- Verificación inmediata: sampling rate = 500 Hz, lista de canales esperada (los 19 estándar), duración no nula.
- Si la carga falla → sujeto a la lista de exclusión, registrar motivo.

### A.2 Definición del montaje
- Aplicar montaje 10-20 estándar (`mne.channels.make_standard_montage('standard_1020')`).
- Verificar que los nombres de canales del archivo coincidan; si hay un canal llamado distinto (e.g., "T7" en lugar de "T3"), mapear según equivalencias 10-20/10-10.
- Asignar tipo de canal: `eeg` para los 19. A1, A2 (si vienen como canales separados) → tipo `misc` para no entrar a análisis posteriores; ya son referencia.

### A.3 Cuantificación inicial
Para cada sujeto guardamos un registro de:
- Duración total (segundos).
- Lista de eventos con sus tiempos y conteo por tipo.
- Estimación inicial de calidad: amplitud RMS por canal, kurtosis por canal. Esto se usa para flagear canales potencialmente malos.

### A.4 Manejo de canales malos
- Inspección automática: canales con amplitud RMS >3 SD por encima de la mediana o por debajo, o con kurtosis >5 sostenida → marcar como `bads`.
- Inspección visual ciega: un revisor del equipo (no neuropsicólogo) revisa la lista de canales malos sin conocer el grupo del sujeto, decide aceptarlos o agregar más.
- Interpolación: canales `bads` se interpolan con `raw.interpolate_bads(reset_bads=True, method='spline')`. Justificación: el spline cubic conserva información espacial razonablemente con 19 canales.
- **Regla dura:** si >4 canales (>20%) están malos en un sujeto, se excluye.

---

## Etapa B. Preprocesamiento de señal

### B.1 Filtrado
- **Filtro pasa-altos:** 1.0 Hz, filtro FIR de fase cero (`mne.filter.filter_data`, `phase='zero'`). Justificación: 0.5 Hz (como en los derivados) deja pasar drifts lentos que afectan PSD posterior; 1 Hz es más estable para análisis espectral en el rango de interés (5–45 Hz). Si quisiéramos delta (<4 Hz) bajaríamos a 0.5, pero delta no es nuestra banda primaria.
- **Filtro pasa-bajos:** 45 Hz, FIR. Elimina interferencia de red eléctrica (50 Hz en Grecia y Colombia) y artefactos musculares de alta frecuencia.
- **Notch:** 50 Hz, ancho 1 Hz (`raw.notch_filter(freqs=[50], notch_widths=1)`). Especifico de Grecia. Si se confirma residuo 50 Hz en datos colombianos, ajustar.
- **Decimación:** NO decimar. 500 Hz es manejable y queremos máxima resolución temporal para detectar transitorios.

### B.2 Re-referenciación
- **Análisis primario:** mantener A1-A2 (linked mastoid), que es la referencia del dataset.
- **Análisis de sensibilidad:** re-referenciar a *Common Average Reference* (CAR). Justificación: A1-A2 puede capturar actividad temporal y subestimar respuestas mediotemporales; CAR distribuye el problema. Reportar ambos.

### B.3 Detección y rechazo de artefactos por ICA

ICA = *Independent Component Analysis*, descompone la señal multicanal en componentes estadísticamente independientes para identificar y remover artefactos.

- Algoritmo: **Infomax extendido** (`method='infomax', fit_params=dict(extended=True)`). Es el estándar para 19 canales en MNE.
- Pre-ICA: filtrar el raw con un pasa-altos a 1 Hz adicional (ya hecho en B.1) y baja varianza dimensional: como tenemos solo 19 canales, ICA produce 19 componentes (no PCA-reducción).
- Identificación automática de componentes oculares: `find_bads_eog` usando Fp1, Fp2 como sustitutos de EOG (no tenemos canal EOG dedicado). Umbral: correlación > 0.7 con el "EOG sustituto".
- Identificación automática de componentes musculares: `find_bads_muscle` (frecuencia media >7 Hz típica, alta varianza, topografía perimetral).
- **Inspección manual ciega:** las componentes propuestas para rechazo se revisan visualmente (topografía, espectro, serie temporal) sin saber el grupo del sujeto. Decisión registrada.
- **Trampa específica de fotostimulación:** la respuesta SSVEP es de alta amplitud y muy estructurada espectralmente (pico afilado a 5/10/15/20 Hz). Algoritmos automáticos pueden confundirla con un artefacto regular. **Decisión:** ninguna componente con pico espectral dominante a una de las frecuencias de estímulo se rechaza automáticamente, requiere justificación adicional por inspección manual (topografía centrada en O1/O2 = ES respuesta neural, no artefacto).
- Componentes rechazadas: se documentan en un log por sujeto. Aplicar `ica.apply(raw, exclude=bad_components)`.

### B.4 Verificación post-ICA
- Espectro promedio post-ICA debe mostrar atenuación de artefactos pero conservar (e.g., en blockes fóticos) el pico a la frecuencia de estímulo.
- Si el pico fótico desaparece tras ICA en un sujeto, revisar componentes rechazadas → posible falso positivo en clasificación de artefactos.

---

## Etapa C. Segmentación por condición

### C.1 Lectura de eventos
- Cargar `events.tsv` con `mne.events_from_annotations`.
- Construir un DataFrame con columnas `onset`, `duration`, `value`, `eye_state_at_event`.
- Calcular para cada momento del registro qué frecuencia de estimulación está activa (estado fótico = `none`, `5Hz`, `10Hz`, `15Hz`, `20Hz`) y cuál es el estado ocular vigente (`eyes_open`, `eyes_closed`, `unknown`).

### C.2 Generación de máscaras temporales
Producir, para cada sujeto, un arreglo del tamaño del registro completo con dos etiquetas en cada muestra:
- `photic_state ∈ {pre, 5Hz, 10Hz, 15Hz, 20Hz, gap, post}`
- `eye_state ∈ {open, closed, unknown}`

Esto permite cualquier consulta tipo "darme todo el EEG donde photic_state==10Hz AND eye_state==closed".

### C.3 Reglas de buffering (períodos de inestabilidad)
- Tras cualquier evento `PHOTO XHz`: descartar los primeros **500 ms** (transitorio inicial de la respuesta SSVEP, no estado estable).
- Tras cualquier transición `open eyes` ↔ `closed eyes`: descartar **500 ms** alrededor de la transición (250 ms antes y 250 ms después).
- Cualquier evento `eye movement`: descartar **±300 ms** alrededor.

### C.4 Definición operacional de las condiciones de análisis
1. `rest_eyes_closed`: del dataset ds004504, registro completo (todo es ojos cerrados, reposo).
2. `photic_5Hz_eyes_closed`: segmentos durante PHOTO 5Hz con eyes_state=closed, post-buffering.
3. `photic_10Hz_eyes_closed`: idem 10 Hz.
4. `photic_15Hz_eyes_closed`: idem 15 Hz.
5. `photic_20Hz_eyes_closed`: idem 20 Hz.
6. (Secundario) `photic_XHz_eyes_open`: segmentos con ojos abiertos durante cada bloque. Se conservan pero análisis primario es eyes-closed.
7. `prestim_eyes_closed`: segmento antes del primer PHOTO event, ojos cerrados. Usado como baseline.

---

## Etapa D. Epoching y rechazo de artefactos

### D.1 Generación de épocas
Para cada condición, dividir la señal continua en épocas de **2 segundos** sin solapamiento (decisión preestablecida en el protocolo). Cada época queda con su etiqueta: `{photic_state, eye_state, subject_id, group}`.

### D.2 Criterios de rechazo por época
Aplicados secuencialmente; si una época falla cualquier criterio, se rechaza:

1. **Amplitud pico-pico**: >150 µV en canales centrales/posteriores, >200 µV en Fp1/Fp2.
2. **Gradiente entre muestras consecutivas**: >75 µV.
3. **Kurtosis por canal en la época**: >5 en cualquier canal.
4. **Varianza demasiado baja**: <0.1 µV² (canal "flat" no detectado antes).
5. **Eventos `eye movement` dentro de la época**: rechazar.
6. **Inconsistencia ocular**: si una época etiquetada `eyes_closed` muestra patrón frontal típico de ojos abiertos (alta amplitud en Fp1/Fp2 + baja alpha occipital), flag como dudosa. Si >20% de las épocas de un sujeto se marcan dudosas, sujeto a revisión manual.

### D.3 Reporte por sujeto
Tabla con: épocas totales originales por condición, épocas rechazadas por cada criterio, épocas finalmente analizadas, segundos limpios por condición. Esta tabla se guarda y se reporta en suplementario.

---

## Etapa E. Extracción de features

Las features se calculan por época y luego se agregan a nivel de **sujeto × condición** (promediando o tomando mediana de las épocas válidas) para entrar a los modelos estadísticos y de ML.

### E.1 Densidad espectral de potencia (PSD)
- Método: **Welch** (`mne.time_frequency.psd_array_welch`), ventana Hanning, segmentos de 2 s, sin solapamiento dentro de la época.
- Resolución espectral: 0.5 Hz.
- Rango: 1–45 Hz.
- Por canal por época.
- Promedio sobre épocas válidas de la misma condición → PSD promedio por canal por sujeto por condición.

### E.2 Potencia absoluta por banda
Sumar PSD en los rangos:
- Delta: 1–4 Hz
- Theta: 4–8 Hz
- Alpha: 8–13 Hz (sub-bandas: low-alpha 8–10 Hz, high-alpha 10–13 Hz)
- Beta: 13–30 Hz
- Gamma baja: 30–45 Hz (limitada por nuestro filtro pasa-bajos)

### E.3 Potencia relativa por banda
`P_relativa_banda = P_absoluta_banda / P_total (1–45 Hz)`. Es la métrica estándar en estudios de demencia EEG porque normaliza por la potencia global del sujeto (que varía mucho entre individuos).

### E.4 Razones de bandas (ratios)
- **Theta/alpha ratio (TAR)**: P(theta) / P(alpha). Aumentada en AD ("slowing posterior").
- **Slow/fast ratio**: (P(delta) + P(theta)) / (P(alpha) + P(beta)). Marcador clásico de "EEG slowing".
- Estas son features convencionales para AD; las incluimos en el set de comparación con literatura previa.

### E.5 Pico alpha individual
- Por sujeto, en la condición de reposo: encontrar la frecuencia con mayor potencia entre 7 y 13 Hz en el promedio occipito-parietal (O1, O2, Pz, P3, P4). Es el **Individual Alpha Frequency (IAF)**. Conocido por disminuir en AD ("alpha slowing").

### E.6 Driving index (la feature primaria de respuesta fótica)
Para cada época en condición `photic_XHz_eyes_closed`, por canal:

```
driving_index(f_stim) = PSD(f_stim) / mediana(PSD en [f_stim - 2, f_stim + 2] Hz, excluyendo f_stim ± 0.5 Hz)
```

Justificación: la mediana del entorno espectral se aproxima al "ruido espectral local"; el cociente expresa cuánto sobresale el pico de estímulo respecto al fondo. Es la métrica SSVEP estándar moderna (e.g., Norcia et al. 2015).

### E.7 Respuesta en armónicos
Para cada frecuencia de estímulo f, calcular driving_index también en 2f y 3f (si están dentro del rango analizable):
- 5 Hz → armónicos en 10, 15 Hz (interesante: 10 Hz también es frecuencia fundamental de otro bloque, así que el armónico se calcula con datos del bloque 5Hz, no del 10Hz).
- 10 Hz → armónicos en 20, 30 Hz.
- 15 Hz → armónicos en 30, 45 Hz.
- 20 Hz → armónicos en 40 Hz (cerca del corte del filtro, riesgo).

Justificación neurofisiológica: la presencia y magnitud de armónicos refleja la no-linealidad de la respuesta visual. La literatura clásica (Rodríguez 2002) describe pérdida de armónicos en AD.

### E.8 Signal-to-Noise Ratio (SNR) del SSVEP
Métrica alternativa al driving index, más robusta:
```
SNR(f_stim) = PSD(f_stim) / promedio(PSD en bins adyacentes ±1 Hz, excluyendo el bin de f_stim)
```
Para épocas con resolución 0.5 Hz, "adyacentes" significa los 4 bins inmediatos. SNR > 1 indica respuesta detectable. SNR > 3 (en dB: >5) suele considerarse respuesta robusta. Conservamos ambos (driving_index y SNR) y reportamos el que mejor discrimine en análisis exploratorio inicial.

### E.9 Reactividad (cambio respecto a baseline)
`reactivity_alpha = [P_alpha(photic_10Hz_eyes_closed) - P_alpha(prestim_eyes_closed)] / P_alpha(prestim_eyes_closed)`

Mide el cambio porcentual en potencia alpha al iniciar la fotostimulación. El sentido esperado depende del fenómeno:
- En 10 Hz cerca de la alpha natural: reactivity_alpha puede AUMENTAR (driving) o DISMINUIR (desincronización dependiente del paradigma). En el dataset de AHEPA con ojos cerrados, esperamos un patrón mixto que es exactamente lo que queremos caracterizar.

### E.10 Conectividad funcional

**Métricas a calcular:**
- **wPLI** (*weighted Phase Lag Index*): `mne_connectivity.spectral_connectivity_epochs(method='wpli')`. Robusto a volume conduction.
- **Imaginary coherence**: idem, `method='imcoh'`. Métrica complementaria.

**Frecuencias y rangos:**
- En condición photic_XHz_eyes_closed, calcular wPLI exactamente en la frecuencia de estímulo (banda estrecha ±0.5 Hz).
- En reposo, calcular wPLI por banda canónica (delta, theta, alpha, beta).

**Pares de electrodos:**
- Por simplicidad y por preservar poder estadístico, definir **regiones de interés (ROIs)**:
  - Posterior: O1, O2, Pz, P3, P4, T5, T6.
  - Central: C3, C4, Cz.
  - Frontal: Fp1, Fp2, F3, F4, F7, F8, Fz.
- Conectividad calculada como promedio de wPLI entre pares cruzando ROIs (posterior-central, posterior-frontal, central-frontal) y dentro de ROIs (within-posterior, within-frontal, within-central).
- Esto produce 6 valores de wPLI por sujeto por condición. Manejable estadísticamente.

**Por qué no conectividad canal-por-canal:**
- 19×18/2 = 171 pares. Con n=88 sujetos, no tenemos poder para detectar y corregir 171 comparaciones. La aproximación ROI es el compromiso estándar.

### E.11 Complejidad (solo si justificable)
Las medidas de complejidad (sample entropy, multiscale entropy, Lempel-Ziv) son populares pero a menudo poco interpretables. **Decisión:** solo se incluye **multiscale sample entropy** (MSE) en condición reposo y en photic_10Hz_eyes_closed, como feature **secundaria con justificación neurofisiológica** (Stam 2005, McBride 2014: reducción de complejidad en AD).
- Parámetros: `m=2`, `r=0.2*SD`, escalas 1–10.
- Si los resultados son no significativos o no interpretables, se mueven al suplementario.

### E.12 Asimetría hemisférica
- Asimetría alfa: `(P_alpha_right - P_alpha_left) / (P_alpha_right + P_alpha_left)` en pares O2-O1, P4-P3, T6-T5. Útil para detectar asimetría focal sugestiva de FTD asimétrica.

---

## Etapa F. Agregación por sujeto y matriz final de features

Por sujeto, condición (rest_eyes_closed, photic_XHz_eyes_closed para X∈{5,10,15,20}), y ROI/canal, producir un vector de features. Combinado en una matriz **sujetos × features**.

Estimación dimensional (conservadora):
- 5 condiciones × 5 features espectrales × 3 ROIs ≈ 75 features espectrales.
- 4 driving_indices × 3 armónicos × 3 ROIs ≈ 36 features driving.
- 4 SNRs SSVEP × 3 ROIs ≈ 12 features SNR.
- 6 wPLI × 5 condiciones ≈ 30 features de conectividad.
- 2 ratios (TAR, slow/fast) × 2 condiciones × 3 ROIs ≈ 12.
- 1 IAF.
- 5 asimetrías × 3 condiciones ≈ 15.
- ~10 features de complejidad.

**Total estimado: 150–200 features por sujeto.**

Con n=88 y ~180 features, estamos en un régimen donde regularización (elastic net) y selección de variables son obligatorias. NO podemos meter todas las features sin reducción dimensional.

---

## Etapa G. Sanity checks finales antes de modelar

Antes de pasar al análisis estadístico, verificar:

1. **Distribución de cada feature**: histograma por grupo. Outliers extremos (>3 SD) se inspeccionan.
2. **Asociación con duración del segmento limpio**: si una feature correlaciona fuertemente con `clean_seconds_per_condition`, hay riesgo de que esa feature codifique cantidad de datos en vez de neurobiología.
3. **Asociación con sexo y edad**: identificar features fuertemente confundidas. Reportar.
4. **Ausencia de NaNs**: cualquier feature con NaN en un sujeto se imputa con mediana de su grupo o se excluye del análisis principal según su impacto.
5. **Visualización en bruto**: PSD promedio por grupo, plot de driving_index occipital por frecuencia × grupo. Estos plots son la sanidad básica antes de cualquier modelo: si el efecto esperado biológicamente no se ve en el plot crudo, no debería verse en el modelo.

---

## Etapa H. Decisiones cerradas y abiertas

### Decisiones cerradas (no cambian sin justificación documentada)
- Longitud de época: 2 s.
- Sin solapamiento.
- Referencia primaria: A1-A2.
- Filtros: 1–45 Hz + notch 50 Hz.
- ICA: Infomax extendido sobre 19 canales.
- Driving index: cociente espectro pico / mediana banda vecina.
- ROIs predefinidas: posterior / central / frontal.
- Análisis primario: ojos cerrados dentro del bloque fótico.

### Decisiones abiertas (a fijar en análisis exploratorio inicial sin tocar resultados primarios)
- Si usar `driving_index` o `SNR_SSVEP` como métrica primaria del SSVEP. Decidir con base en cuál tenga distribución más estable y correlación más fuerte con literatura. Cualquier decisión se documenta y se reporta el otro como sensibilidad.
- Si incluir IAF como feature predictora o solo descriptiva. Decidir según si añade información independiente de las potencias de banda en correlación.
- Cómo manejar sujetos sin datos en alguna frecuencia (sub-set strict vs imputación). Decisión: empezar con strict (solo sujetos con datos en las 4 frecuencias en al menos eyes-closed) y reportar análisis con imputación como sensibilidad.

---

## Etapa I. Estructura de código y outputs

Repositorio sugerido (mismo del Paso 9 al final):

```
codigo/
├── 00_audit.py              # Auditoría BIDS, calidad por sujeto, exclusiones
├── 01_preprocess.py         # Carga, filtros, ICA, rechazo, guarda epochs.fif
├── 02_segment_conditions.py # Aplicar máscaras temporales, generar épocas
├── 03_features_spectral.py  # PSD, potencia banda, ratios, IAF
├── 04_features_ssvep.py     # Driving index, SNR, armónicos, reactividad
├── 05_features_connectivity.py # wPLI, imcoh por ROI
├── 06_features_complexity.py   # MSE (opcional)
├── 07_aggregate.py          # Construir matriz sujetos × features
├── 08_stats.R               # Modelos mixtos en R (lme4, emmeans)
├── 09_ml_pipeline.py        # LOSO CV, elastic net, RF, métricas, permutación
├── 10_figures.py            # Generar figuras del paper
└── utils/
    ├── bids_loader.py
    ├── events_parser.py
    └── plotting.py
```

Cada script: input = directorio con datos crudos + tabla de exclusiones; output = archivos parquet/HDF5 con resultados intermedios + un log JSON con parámetros usados y warnings encontrados. Esto permite re-correr cualquier etapa sin re-correr las anteriores.
