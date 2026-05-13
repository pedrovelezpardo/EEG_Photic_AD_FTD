# Paso 2 — Preguntas de investigación e hipótesis

**Framing elegido:** Neurofisiológico-primario. La contribución central del paper es caracterizar la respuesta EEG a estimulación fótica intermitente como fenotipo diferencial entre AD, FTD y controles. El componente de Machine Learning entra como validación secundaria, no como resultado principal.

---

## 1. Pregunta de investigación principal

**En adultos con enfermedad de Alzheimer (AD), demencia frontotemporal (FTD) y controles cognitivamente sanos (CN), ¿la respuesta EEG a estimulación fótica intermitente a 5, 10, 15 y 20 Hz —medida en términos de amplitud espectral en la frecuencia fundamental, sus armónicos, y conectividad funcional occipito-parietal— difiere entre los tres grupos diagnósticos, después de ajustar por edad, sexo y duración de segmento útil?**

**Por qué esta pregunta y no otra:**

- Es la pregunta más fuerte biológicamente: aprovecha el rasgo distintivo del dataset (la fotostimulación) que NeuroFusionNet ignoró.
- No depende de clasificar correctamente a cada sujeto, depende de detectar **efectos de grupo** estadísticamente robustos. Esto sobrevive mejor a n=88 que un clasificador.
- Es replicable conceptualmente con cualquier dataset de fotostimulación, mientras que la clasificación con ML específica del dataset no lo es.
- Se conecta con literatura clásica (Politoff 1992; Pakhomov 1998; Rodríguez 2002) que describió alteración del driving en AD, pero con métodos antiguos (coherencia clásica, n pequeño, sin FTD).
- Permite contribuir a la diferencia conocida en clínica: FTD muestra EEG "relativamente normal" mientras AD muestra alteraciones marcadas. Esta asimetría no se ha cuantificado modernamente con fotostimulación en una sola cohorte.

---

## 2. Preguntas secundarias

**PS1 (fisiológica, dirigida)** ¿Existe una jerarquía AD < FTD ≤ CN en el "índice de driving fótico" (potencia en la frecuencia de estímulo relativa al ruido espectral circundante) en electrodos occipito-parietales, principalmente para 10 Hz (banda alfa)?

**PS2 (fisiológica, multivariada)** ¿La conectividad funcional robusta a artefactos de volumen-conducción (wPLI, imaginary coherence) entre regiones occipito-parietal y central durante fotostimulación discrimina AD de FTD mejor que el espectro de potencia univariado?

**PS3 (predictiva, secundaria)** ¿Cuál es el valor predictivo INCREMENTAL de las features fóticas sobre las features de reposo (mismos sujetos, ds004504) para clasificación a tres grupos, usando regresión logística elastic net con validación leave-one-subject-out (LOSO) y reporte de intervalos de confianza bootstrap por sujeto?

**PS4 (asociación clínica, exploratoria)** Dentro del grupo AD, ¿las features fóticas occipito-parietales (driving en alfa, conectividad) correlacionan con MMSE como medida de severidad, controlando por edad?

---

## 3. Hipótesis formales

### H1 (primaria) — Amplitud espectral en la frecuencia de estímulo
> La amplitud del pico espectral en la frecuencia de estimulación (5, 10, 15, 20 Hz) en el promedio de electrodos occipito-parietales (O1, O2, Pz, P3, P4) durante el respectivo bloque PHOTO XHz será **menor en AD que en CN**, con un efecto principal de grupo significativo (p < 0.05 corregido por FDR sobre las 4 frecuencias) en un modelo lineal mixto que controla por edad (continua), sexo (M/F) y duración del segmento limpio analizable (continua, en segundos).

### H2 (primaria) — Índice de driving fótico
> El "índice de driving" definido como `[potencia en f_estímulo] / [potencia mediana en banda ±2 Hz excluyendo f_estímulo y sus armónicos]` será **menor en AD que en CN**, principalmente para f=10 Hz en sitios occipito-parietales, con tamaño de efecto Hedges' g ≥ 0.5. Hipótesis direccional secundaria: el patrón en FTD será **intermedio** o **estadísticamente equivalente a CN** (test de equivalencia, no solo ausencia de diferencia).

### H3 (secundaria) — Conectividad funcional fótica
> Durante el bloque PHOTO 10Hz, el wPLI promedio entre electrodos posteriores (O1, O2, Pz, P3, P4, T5, T6) será **menor en AD que en CN**, con FTD mostrando un patrón intermedio. Diferencia evaluada con modelo lineal mixto ajustado por edad, sexo y duración del segmento.

### H4 (secundaria, predictiva) — Performance mínima esperada
> Un modelo de regresión logística elastic net entrenado **solo con features fóticas** logrará balanced accuracy a tres grupos significativamente superior al azar (33.3%), con IC95% bootstrap por sujeto que excluye 33.3%. Estimación a priori: balanced accuracy 0.50–0.65 sería un resultado realista y publicable. **Si superamos 0.70 sin validación externa, hay que sospechar fuga de datos.**

### H5 (secundaria, predictiva) — Valor incremental
> La balanced accuracy del modelo que combina **features fóticas + features de reposo** será mayor que la del modelo que usa **solo features de reposo**, con Δ ≥ 0.05 y un test de permutación por sujeto (n=5000 permutaciones) p < 0.05. Este es el "incremental utility test" verdaderamente clínico.

### H6 (exploratoria) — Asociación con severidad
> Dentro del grupo AD, las features fóticas occipito-parietales correlacionarán con MMSE controlando por edad (correlación parcial de Spearman, p < 0.05 sin corrección por ser exploratorio, reportar tamaño de efecto). **Nota crítica:** esta correlación se examina SOLO dentro de AD para evitar el artefacto MMSE-perfecto entre grupos.

---

## 4. Hipótesis nulas (preregistradas)

- H1₀: No hay diferencia entre grupos en amplitud espectral occipito-parietal en ninguna frecuencia de estímulo después de ajustar covariables.
- H2₀: El índice de driving es estadísticamente equivalente en los tres grupos (test de equivalencia con margen ε predefinido, ver SAP).
- H3₀: El wPLI posterior es equivalente en AD, FTD y CN durante fotostimulación.
- H4₀: La balanced accuracy del modelo fótico no supera el 33.3% (azar) con IC95%.
- H5₀: La combinación fótico+reposo no supera a reposo solo (Δ accuracy = 0).

---

## 5. Lo que NO vamos a hacer (para evitar la trampa típica)

- **No** reportaremos accuracy a nivel época. Solo a nivel sujeto.
- **No** usaremos MMSE como feature.
- **No** entrenaremos deep learning como resultado principal. Si se incluye DL, será como apéndice exploratorio con CV LOSO y honestidad sobre el riesgo de overfitting con n=88.
- **No** prometeremos aplicabilidad clínica directa. Posicionaremos como "evidencia preliminar para validación futura en cohortes independientes".
- **No** ocultaremos resultados no significativos. Pre-registro completo de las hipótesis, incluyendo las que no se confirmen.
- **No** reportaremos "accuracy > 95%" sin escrutinio. Si nos sale, asumimos fuga de datos antes que celebrarlo.

---

## 6. Cómo conectan estas preguntas con la estructura del paper

| Pregunta | Resultado primario | Sección donde aparece |
|---|---|---|
| PP (principal) | Tabla 2: efectos de grupo en amplitud espectral por frecuencia y región | Resultados §3.1 |
| PS1 (jerarquía driving) | Figura 2: violin plots del índice de driving por grupo × frecuencia × ROI | Resultados §3.2 |
| PS2 (conectividad) | Figura 3: matriz wPLI por grupo en bloque 10 Hz | Resultados §3.3 |
| PS3 (predictivo) | Tabla 3: AUC/balanced accuracy por modelo (reposo, fótico, combinado) | Resultados §3.4 |
| PS4 (MMSE-AD) | Figura 4 supplementaria: scatter dentro de AD | Suplementario S1 |

---

## 7. Verificación lógica

Antes de avanzar al protocolo metodológico, hay tres preguntas que el revisor 2 va a hacer y que debemos tener respondidas:

1. **¿Por qué 5, 10, 15, 20 Hz y no otras frecuencias?** Porque son las únicas que el dataset codifica formalmente como eventos. Limitación honesta, no decisión.
2. **¿Por qué occipito-parietal y no frontal?** Porque la respuesta fótica (SSVEP / photic driving) es generada en córtex visual primario y se propaga occipito-parietal. La literatura clásica (Rodríguez 2002, Politoff 1992) muestra el efecto principal allí. Si encontramos algo en frontal, será un hallazgo exploratorio.
3. **¿Por qué wPLI y no coherencia?** Porque wPLI es robusto a artefactos de volumen conducción con 19 canales (que es bajo para conectividad). Coherencia clásica con 19 canales y referencia A1-A2 es notoriamente vulnerable a falsos positivos. Esta es una mejora metodológica defendible.
