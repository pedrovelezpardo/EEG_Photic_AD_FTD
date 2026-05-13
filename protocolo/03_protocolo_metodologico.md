# Paso 3 — Protocolo metodológico

## 1. Tipo de estudio

Estudio **observacional, transversal, comparativo de tres grupos**, basado en **análisis secundario de dos datasets de acceso abierto** con los mismos participantes:
- ds006036 — EEG con fotostimulación intermitente.
- ds004504 — EEG de reposo (ojos cerrados).

Se trata de un análisis secundario porque los datos ya fueron recolectados por otro equipo (AHEPA Thessaloniki, Grecia) para fines clínicos rutinarios, y nosotros los analizamos *post hoc* con una pregunta de investigación nueva. No requiere aprobación ética nueva porque los datos están des-identificados y publicados bajo licencia CC0; sí debe mencionarse en métodos que el estudio original fue aprobado por el comité ético de AHEPA (protocolo 142/12-04-2023) y que nuestro análisis no levanta riesgos adicionales sobre los participantes.

El estudio será **pre-registrado** antes de cualquier análisis sobre los datos. Sitios estándar: [OSF Registries](https://osf.io/registries/) o [AsPredicted](https://aspredicted.org). El pre-registro debe contener: hipótesis, definición exacta de outcomes primarios y secundarios, plan estadístico, regla de stopping (no la hay aquí porque n es fijo), criterios de exclusión preestablecidos.

**Por qué pre-registro importa aunque sean datos secundarios:** porque cualquiera puede mirar los datos abiertos y "ajustar" hipótesis a lo que ya vio. Pre-registrar nuestras hipótesis con timestamp es la única forma de demostrar que las hipótesis precedieron al análisis. Revistas como *Brain Communications*, *NeuroImage: Clinical*, y *eLife* lo valoran explícitamente.

## 2. Población

### Población diana (a la que queremos generalizar)
Adultos de 50–80 años con diagnóstico clínico de probable enfermedad de Alzheimer o demencia frontotemporal según criterios consensuados vigentes al momento de la recolección (NIA-AA para AD; criterios de Rascovsky para variantes de FTD), y adultos cognitivamente sanos pareados por edad.

### Población accesible (a la que sí podemos acceder)
Los 88 sujetos disponibles en ds006036 / ds004504, reclutados consecutivamente en el 2.º Departamento de Neurología del Hospital AHEPA, Tesalónica, Grecia. El estudio descriptor original no informa criterios diagnósticos formales por sujeto; asumimos que se aplicaron las guías estándar del servicio neurológico de AHEPA, y reportaremos esta limitación honestamente.

### Muestra final analizada
Subconjunto de los 88 sujetos que cumplan los criterios de inclusión a nivel de sujeto definidos abajo. Anticipamos pérdida marginal (estimado 0–10% de sujetos) por insuficiencia de datos limpios por condición.

## 3. Criterios de inclusión / exclusión

### A nivel de sujeto (decisión binaria: entra o no entra al análisis)

**Criterios de inclusión:**
1. Diagnóstico registrado en `participants.tsv` (AD, FTD, o CN). Cualquier categoría diferente o ausente excluye.
2. Disponibilidad de archivo EEG `.set` tanto en ds006036 (fotostimulación) como en ds004504 (reposo) para el mismo `participant_id`. Esto garantiza que cada sujeto contribuye con ambas condiciones (análisis intra-sujeto).
3. Edad ≥ 40 años (algunos sujetos están en 44–49). No excluimos por edad joven, pero registramos como variable.
4. MMSE disponible (todos los 88 lo tienen, según verificamos).

**Criterios de exclusión:**
1. Archivo EEG corrupto o ilegible tras intento de carga con MNE-Python (esperado en 0–2 sujetos).
2. Menos de 19 canales EEG válidos tras inspección. Si un canal está mal (ruido constante, flat), se interpola, pero si hay >4 canales muertos, el sujeto sale (criterio convencional: 80% de canales útiles mínimo).
3. **Menos de 4 segundos limpios por frecuencia de estímulo** en el bloque PHOTO XHz, considerando tanto segmentos eyes-open como eyes-closed dentro del bloque. Esto es lo mínimo para una FFT (transformada de Fourier rápida) confiable con resolución de 0.5 Hz.
4. **Menos de 60 segundos limpios totales de EEG de reposo** en ds004504 después de rechazo de artefactos. Esto es el mínimo para estimaciones espectrales estables en reposo.
5. Diagnóstico ambiguo o reportado fuera de las tres categorías (AD/FTD/CN). De los 88 actuales ninguno cae aquí, pero queda como criterio formal.

**Lo que NO es criterio de exclusión:**
- Edad atípica (44, 49, 53 años en grupos de demencia). Estos sujetos se incluyen pero se reportan y se hace análisis de sensibilidad sin ellos.
- MMSE muy bajo (4, 6, 9). Se incluyen porque representan AD severo y son parte del espectro clínico.
- Sexo. No se excluye, se ajusta como covariable y se hace análisis de sensibilidad estratificado.

### A nivel de época / segmento EEG (decisión continua: qué segmentos del registro entran)

Aquí definimos qué fragmentos del EEG sobreviven al análisis. Es el lugar donde más decisiones técnicas se acumulan.

**1. Segmentación por condición.** A partir de los marcadores en `events.tsv`:

- **Bloque fótico por frecuencia**: ventana desde el evento `PHOTO XHz` hasta el siguiente evento `PHOTO YHz` (o fin de registro). Esto da bloques de ~18–22 segundos por frecuencia.
- **Dentro de cada bloque**, separar segmentos `eyes-open` y `eyes-closed` usando los eventos respectivos. Cada bloque típicamente tiene varios cambios de estado ocular.
- **Pre-estímulo**: ventana desde el inicio del registro hasta el primer evento `PHOTO 5Hz`. Suele ser 1–6 segundos. Se usa solo como baseline para cálculo de reactividad (cambio porcentual de potencia respecto a basal).
- **EEG de reposo (ds004504)**: registro completo, ojos cerrados, sin estímulo. Se trocea en épocas no superpuestas.

**2. Epoching (cortar en segmentos de igual duración).**
- **Longitud de época primaria**: 2 segundos (rinde resolución espectral de 0.5 Hz, mínimo para distinguir 5 Hz del ruido de banda alfa).
- **Solapamiento**: 0%. Sin solapamiento es más conservador y evita inflar correlaciones temporales artificialmente.
- **Análisis de sensibilidad**: repetir todo con épocas de 1 s y 4 s.

**3. Rechazo de épocas con artefactos detectables.**

Criterios automáticos, aplicados secuencialmente:

a) **Rechazo por amplitud absoluta**: cualquier época con voltaje pico-pico >150 µV en cualquier canal EEG (excluyendo Fp1/Fp2 donde son comunes los artefactos oculares y se permitirá 200 µV) → rechazada.

b) **Rechazo por gradiente**: variación >75 µV entre muestras consecutivas en cualquier canal → rechazada.

c) **Rechazo por kurtosis**: épocas con kurtosis >5 en cualquier canal (señal demasiado puntiaguda, típica de artefacto transitorio) → rechazada.

d) **Rechazo por eventos `eye movement`**: si un evento `eye movement` cae dentro de una época, esa época se rechaza. Los movimientos oculares contaminan severamente la respuesta visual posterior, que es justo lo que queremos medir.

e) **Rechazo por inconsistencia con el estado ocular declarado**: si una época cae en un segmento etiquetado como `eyes-closed`, pero el espectro frontal muestra patrón típico de ojos abiertos (potencia alpha occipital baja, alta varianza frontal), se inspecciona. Si más del 20% de épocas de un sujeto tienen esta inconsistencia, se marca el sujeto como dudoso.

**4. Criterios mínimos de retención post-rechazo:**
- ≥ 60% de las épocas originales deben sobrevivir el rechazo para que la condición sea analizable.
- ≥ 4 segundos limpios por frecuencia × estado ocular (si analizamos por separado).
- Si un sujeto no cumple en al menos 2 de las 4 frecuencias, sale del análisis principal pero entra a un análisis de sensibilidad menos restrictivo.

## 4. Auditoría de calidad del dataset (antes de analizar)

Pasos a ejecutar y documentar:

1. **Validación BIDS:** correr `bids-validator` (CLI o Python) sobre ambos datasets recién descargados. Documentar TODOS los errores y warnings. Clasificar en:
   - **Bloqueantes** (impiden cargar datos correctamente): ej. archivos faltantes, sampling rate inconsistente. Estos hay que arreglar antes de continuar.
   - **Cosméticos** (campos metadata faltantes, no afectan análisis): se documentan en el suplementario y se sigue.

   El usuario reportó "88 errores" en ds006036. Inspección rápida sugiere que probablemente son cosméticos (sidecars JSON incompletos), pero hay que verificar.

2. **Cargar cada sujeto** con MNE-Python (`mne.io.read_raw_eeglab`) y registrar:
   - Sampling rate efectivo (verificar que sea 500 Hz en todos).
   - Lista de canales (verificar que sean los 19 esperados; flagear si hay diferencias).
   - Duración total del registro en segundos.
   - Número de cada tipo de evento en `events.tsv`.
   - Cualquier error o warning de carga.

3. **Producir tabla de calidad**: una fila por sujeto, columnas: duración total, eventos PHOTO 5/10/15/20 (sí/no), número de eventos eye_movement, duración limpia estimada por condición. Esta tabla va al suplementario y guía exclusiones a nivel sujeto.

4. **Verificación de consistencia ds006036 ↔ ds004504**: confirmar que `participant_id` X corresponde a la misma persona en ambos datasets. Comparar metadatos (edad, sexo, grupo, MMSE) → deben ser idénticos.

5. **Verificación de derivados**: si los archivos derivados están disponibles para todos los sujetos. Si hay sujetos con raw pero sin derivado (o viceversa), documentar.

6. **Comparación raw vs derivados en 3 sujetos**: cargar ambos para 3 sujetos representativos (uno por grupo) y comparar espectro. Esto verifica que nuestro pipeline desde raw produzca resultados comparables, y que ASR de los autores no haya borrado señal fótica.

## 5. Manejo explícito de los errores BIDS

Plan de acción concreto, independiente de qué errores aparezcan:

- **Si son archivos faltantes:** descargar de nuevo, verificar checksum. Si persisten, contactar a los autores o reportar en OpenNeuro.
- **Si son campos metadata faltantes en JSON:** parchear localmente con valores razonables (e.g., `PowerLineFrequency: 50` para Grecia, `Manufacturer: "Nihon Kohden"`). Esto no afecta análisis, solo cumplimiento BIDS estricto.
- **Si son inconsistencias entre `participants.tsv` y archivos individuales:** mantener `participants.tsv` como fuente de verdad y documentar discrepancias.
- **Si son problemas con eventos:** los eventos son críticos. Cualquier inconsistencia se inspecciona manualmente y se corrige en una copia local. NO modificamos los archivos del dataset original.

**Decisión clave:** todos los parches a metadatos se documentan en un archivo `audit/bids_validation_report.md` y se versionarán en GitHub. Cualquier persona que quiera reproducir el análisis recibe el dataset original + nuestros parches + nuestro código.

## 6. Manejo de eventos de cierre ocular, movimiento y artefactos

El protocolo de los autores entremezcla apertura/cierre ocular dentro de cada bloque PHOTO. Esto exige una segmentación cuidadosa.

### Estrategia de segmentación

Para cada bloque `PHOTO XHz` (X = 5, 10, 15, 20):

1. **Tomar los eventos `open eyes` y `closed eyes` dentro del bloque.**
2. **Construir segmentos `eyes-closed_photic_XHz`**: tiempo entre cada `closed eyes` y el siguiente `open eyes` (o fin del bloque). Estos son los segmentos donde el sujeto está recibiendo destellos con ojos cerrados.
3. **Construir segmentos `eyes-open_photic_XHz`**: tiempo entre cada `open eyes` y el siguiente `closed eyes` (o fin del bloque). Estos son los segmentos con destellos y ojos abiertos.
4. **Excluir los primeros 500 ms tras cada transición ocular** (período de inestabilidad, blinks, ajuste pupilar).
5. **Excluir épocas que contengan un evento `eye movement`**.

### Justificación neurofisiológica
La respuesta photic driving es MÁS FUERTE con ojos cerrados (pupila abierta, sin saccades). Tradicionalmente la clínica EEG hace estimulación fótica con ojos cerrados precisamente por esto. El protocolo de AHEPA con alternancia ojos-abiertos/cerrados nos da la oportunidad inusual de comparar driving en ambos estados:

- **Análisis primario**: usar segmentos `eyes-closed_photic_XHz` (la condición estándar clínica, mayor señal).
- **Análisis secundario**: comparar `eyes-closed` vs `eyes-open` dentro del bloque fótico, por grupo. Si AD pierde la diferencia esperada eyes-closed > eyes-open en driving alfa, eso sería un hallazgo adicional.

### Manejo de "Photo/HV mark"
Estos son pulsos de sincronización hardware cada destello, no marcadores experimentales. NO se usan para segmentación, solo se ignoran o se usan para verificar que las frecuencias declaradas son las reales (contando pulsos por unidad de tiempo).

### Datos sin etiqueta de estado ocular
Algunas épocas pueden caer en un periodo sin un evento ocular reciente (ej., antes del primer `open eyes` o `closed eyes` en el registro). Para estas épocas:
- Si están en pre-estímulo (antes de PHOTO 5Hz): se asumen ojos cerrados (estado por defecto del protocolo).
- Si están dentro de un bloque PHOTO sin transición ocular registrada: se marcan como `eye_state_unknown` y se excluyen del análisis primario, se incluyen en sensibilidad.

## 7. Elección entre datos crudos y derivados

**Decisión ya tomada con el usuario: pipeline desde RAW en MNE-Python.**

Justificación reforzada:

- **Reproducibilidad**: los derivados fueron generados con EEGLAB en MATLAB con parámetros específicos. Reproducirlos en MNE-Python con código abierto y exhaustivamente documentado es una contribución metodológica per se.
- **Control de la limpieza**: ASR con SD=15 (ds006036) y SD=17 (ds004504) son agresivos. Es plausible que componentes ICA marcadas como "eye artifacts" por ICLabel sean en realidad respuestas occipitales legítimas durante fotostimulación (porque la respuesta SSVEP fuerte puede confundirse con artefactos oculares estructurados). Queremos auditar esto.
- **Sensibilidad**: queremos demostrar que el efecto principal (PP, H1, H2) es robusto a la elección de pipeline. Si solo usamos derivados, no podemos hacer esa afirmación.

**Plan dual:**
- Pipeline principal: RAW → preprocesamiento propio en MNE → análisis.
- Análisis de sensibilidad: derivados de los autores → mismo análisis estadístico. Reportar como tabla comparativa en suplementario.

## 8. Análisis de sensibilidad (preregistrados)

Estos son análisis adicionales que se corren para verificar que los resultados principales no dependen de decisiones específicas del pipeline.

1. **Pipeline alternativo:** repetir todo usando los derivados de los autores en lugar del RAW preprocesado nuestro.
2. **Longitud de época:** repetir con épocas de 1 s y de 4 s en lugar de 2 s.
3. **Referencia EEG alternativa:** repetir con *Common Average Reference* (CAR) en lugar de A1-A2. CAR puede dar mejor estimación de fuentes locales en setups de 19 canales.
4. **Umbrales de rechazo artefactual menos estrictos:** subir el umbral de amplitud de 150 a 200 µV; ver si más épocas modifican el efecto.
5. **Excluir sujetos atípicos:** análisis sin los sujetos AD <55 años (n=3) y FTD <50 años (n=2). Si el efecto principal persiste, está robusto a estos casos atípicos.
6. **Excluir AD severos:** análisis sin sujetos con MMSE <10 (n≈3). Si el efecto persiste, no depende de los casos más extremos.
7. **Estratificación por sexo:** análisis separado en hombres y mujeres. Si el efecto es solo en uno de los sexos, hay que reportarlo explícitamente.
8. **Restricción a `eyes-closed_photic` solamente:** si el análisis primario usa todas las épocas válidas, repetir solo con ojos cerrados (el segmento más limpio y clínicamente estándar).
9. **Solo subgrupo con datos completos en las 4 frecuencias fóticas:** análisis restringido a sujetos con datos válidos en 5, 10, 15, y 20 Hz (el grupo más "limpio").

Cada análisis de sensibilidad produce una tabla con: efecto observado en el análisis principal, efecto en el análisis de sensibilidad, intervalo de confianza, conclusión sobre robustez. Esta tabla va al suplementario.

## 9. Manejo de variables potencialmente confusoras

Identificamos y trataremos:

| Variable | Tipo de manejo | Justificación |
|---|---|---|
| Edad | Covariable continua en todos los modelos | Conocido efecto sobre EEG en alpha y conectividad. |
| Sexo | Covariable binaria en todos los modelos | Diferencias de sexo en EEG documentadas; nuestra muestra desbalanceada. |
| Duración del segmento limpio analizable | Covariable continua | Mejor estimación con más datos → variable instrumental, no biológica. |
| MMSE | NO covariable en modelos principales. Sí en análisis de asociación dentro de AD. | Como tiene techo en CN, lo incluir como covariable es matemáticamente equivalente a quitar el efecto de grupo. |
| Duración de enfermedad | Solo descriptiva en Tabla 1 | No fue recogida sistemáticamente por sujeto en metadata (solo mediana global). |
| Medicación | NO disponible en metadata | Se reconoce como limitación. |
| Comorbilidades | NO disponible | Limitación explícita. |

## 10. Tamaño muestral y poder estadístico

**El n está fijado por el dataset** (88 sujetos, distribución 36/29/23). No hay cálculo prospectivo de tamaño muestral; es un análisis secundario.

Sí podemos calcular **poder retrospectivo** para detectar efectos de magnitud realista:

- Para una comparación entre dos grupos (e.g., AD vs CN, n=36+29=65) con t-test de Welch y α=0.05 bilateral: poder >80% para detectar Cohen's d ≥ 0.7 (efecto medio-grande). Para detectar d=0.5 (medio) el poder cae a ~60%.
- Para un ANCOVA de tres grupos con n=88 total y dos covariables (edad, sexo): poder >80% para detectar f²=0.18 (efecto medio-grande).
- **Limitación explícita**: este estudio está subpoderado para detectar efectos pequeños. Resultados negativos NO descartan la existencia de diferencias, solo establecen que no detectamos diferencias de magnitud media o grande.

Esto se reporta en métodos y limitaciones.

## 11. Apertura y reproducibilidad

Compromisos del equipo:

1. **Pre-registro** en OSF antes de cualquier análisis de resultados.
2. **Repositorio GitHub público** con todo el código de procesamiento y análisis.
3. **Notebooks reproducibles** que tomen los datos crudos de OpenNeuro y produzcan todas las figuras y tablas del paper.
4. **Reportar TODOS los resultados pre-registrados**, incluidos los negativos.
5. **Versiones exactas** de software (MNE-Python, scikit-learn, statsmodels) reportadas en `requirements.txt`.
6. **Sin selección post-hoc** de análisis. Si surgieren análisis exploratorios después de mirar los datos, se marcan claramente como "exploratorios, no pre-registrados".

## 12. Cronograma realista

Estimación conservadora para tres investigadores trabajando part-time:

- Semanas 1–2: Descarga, auditoría, validación BIDS, primer análisis exploratorio (sin tocar hipótesis primarias).
- Semanas 3–4: Pre-registro en OSF. Implementación del pipeline desde raw.
- Semanas 5–8: Extracción de features (espectro, driving index, conectividad).
- Semanas 9–10: Análisis estadístico principal (modelos mixtos, corrección FDR).
- Semanas 11–12: Pipeline de ML con LOSO, bootstrap, permutación.
- Semanas 13–14: Análisis de sensibilidad completo.
- Semanas 15–18: Redacción manuscrito.
- Semanas 19–20: Revisión interna por neuropsicólogo y co-autores.
- Semana 21: Submission.

Total: ~5 meses de trabajo activo. Realista para un equipo de 3 personas.
