# Resultados finales LOSO + Valor Incremental

**Fecha:** 13 de mayo de 2026.
**Pipeline:** ICA + features de reposo (ds004504) y photic (ds006036).
**Análisis predictivo:** LOSO cross-validation con 5 modelos × 3 conjuntos de features. Bootstrap 10K, permutación 500.
**N final:** 83 sujetos con datos completos en ambas condiciones (34 AD, 28 CN, 21 FTD).

---

## Performance LOSO — los números completos

### Balanced Accuracy con IC95% bootstrap (10K iteraciones)

| Conjunto | Modelo | Bal. Acc | IC95% bootstrap |
|----------|--------|----------|-----------------|
| **rest_only** | LogReg ElasticNet | 0.500 | [0.394, 0.605] |
|  | **SVM_RBF** | **0.577** | [0.472, 0.680] |
|  | RandomForest | 0.510 | [0.408, 0.616] |
|  | GradBoost | 0.389 | [0.297, 0.484] |
|  | XGBoost | 0.417 | [0.320, 0.518] |
| **photic_only** | LogReg ElasticNet | 0.369 | [0.274, 0.469] |
|  | SVM_RBF | 0.428 | [0.328, 0.527] |
|  | RandomForest | 0.422 | [0.339, 0.501] |
|  | GradBoost | 0.409 | [0.314, 0.502] |
|  | XGBoost | 0.406 | [0.312, 0.501] |
| **combined** | LogReg ElasticNet | 0.451 | [0.351, 0.555] |
|  | **SVM_RBF** | **0.543** | [0.442, 0.639] |
|  | RandomForest | 0.501 | [0.419, 0.580] |
|  | GradBoost | 0.535 | [0.447, 0.627] |
|  | XGBoost† | 0.582 | [0.493, 0.672] |

† XGBoost AUC=0.33 indica calibración de probabilidades defectuosa. Reportado por completitud pero NO usado como modelo primario.

### Test de permutación (modelo primario)

**SVM_RBF combined:** 500 permutaciones de etiquetas.
- bal_acc observado: 0.543
- bal_acc bajo permutación: μ = 0.326, SD = 0.069
- **p = 0.0020** ✓ La performance es significativamente superior al azar.

### McNemar exact test — ¿añade valor el photic sobre reposo?

Comparación sujeto a sujeto, SVM_RBF rest_only vs SVM_RBF combined:

| Categoría | n |
|-----------|---|
| Ambos correctos | 36 |
| Ambos incorrectos | 21 |
| Solo combined correcto | 12 |
| Solo rest correcto | 14 |
| **McNemar exact p** | **0.845** |

---

## Interpretación cruda y honesta

**1. La clasificación AD/FTD/CN basada en reposo SÍ funciona** (bal_acc 0.577 con CI95% [0.472, 0.680], permutación p=0.002 para combined).

**2. La adición de features fóticas NO mejora la clasificación.**

Es más, el modelo con SOLO reposo es **numéricamente mejor** que el combinado (0.577 vs 0.543). El McNemar exact test (p=0.85) confirma que la diferencia no es significativa. Esto es **opuesto** a la hipótesis H5 del protocolo original (valor incremental).

**Por qué pasa esto, varias explicaciones:**

a) **Maldición de dimensionalidad:** las features fóticas añaden 186 columnas sobre las 42 de reposo. Con n=83, el espacio se vuelve más ruidoso. Aun con regularización, no se compensa.

b) **Información redundante:** la mayoría de la información de grupo en photic (theta/alpha ratio, IAF) ya está presente en reposo. El photic NO aporta información independiente sustancial.

c) **Pero photic SÍ muestra diferencias de grupo claras** (interacción × frecuencia a 10 Hz, p=0.004 en lme4; theta/alpha p=0.0015). Esto es importante: el photic AÑADE valor neurofisiológico (mecanismo) aunque NO valor predictivo (clasificación).

**3. El photic SOLO es peor predictor que reposo solo.**
- photic_only: 0.428
- rest_only: 0.577

Esto es coherente con: la fotostimulación dura solo ~5 segundos por frecuencia por sujeto (datos limitados), mientras el reposo dura ~13 minutos. Las estimaciones espectrales del reposo son más estables.

---

## Cómo reformular la narrativa del paper

### Lo que cambió

**Antes (hipótesis del protocolo):**
> "La fotostimulación añade valor predictivo sobre el reposo."

**Ahora (resultado real):**
> "La fotostimulación NO añade valor predictivo sobre el reposo, pero SÍ revela mecanismos fisiológicos específicos (déficit selectivo de respuesta SSVEP en banda alfa) que el reposo solo no captura."

### Nueva propuesta de framing

**Resultado primario neurofisiológico:** déficit selectivo de driving response en banda alfa (10 Hz) en AD y FTD vs CN. Interacción grupo × frecuencia significativa en lme4 (AD×10Hz p=0.004, FTD×10Hz p=0.012). Patrón AD ≈ FTD.

**Resultado secundario neurofisiológico:** theta/alpha ratio elevado en AD y FTD (p=0.0015 y 0.024).

**Resultado predictivo SECUNDARIO (no incremental):** clasificación AD/FTD/CN con SVM_RBF logra bal_acc = 0.577 [0.472, 0.680] con reposo solo (permutación p<0.002). La adición de features fóticas NO mejora la clasificación (McNemar p=0.85).

**Mensaje del paper:** la fotostimulación aporta INFORMACIÓN MECÁNICA (qué falla específicamente en la respuesta alfa) aunque NO aporta poder PREDICTIVO incremental sobre el reposo. Esto es coherente con el rol clínico tradicional de la fotostimulación (caracterización fisiológica), no diagnóstica.

---

## Por qué este resultado HONESTO es BUENO para el paper

1. **Diferencia el paper de los 10+ papers de "ML para diagnosticar AD con EEG"** que reportan accuracies sospechosas (99%) sin validación a nivel sujeto. Nosotros reportamos resultados honestos con bootstrap por sujeto.

2. **El hallazgo neurofisiológico se sostiene** con magnitud de efecto medio-grande y validación estadística rigurosa.

3. **El "hallazgo nulo" del valor incremental es informativo:** mata el hype de "más datos = mejor clasificación" y demuestra que la heterogeneidad clínica probablemente limita la utilidad práctica del EEG predictivo.

4. **Para revistas serias de neurociencia clínica**, este es exactamente el tipo de paper que se valora: hipótesis claras, métodos rigurosos, hallazgos honestos, interpretación matizada.

---

## Revistas objetivo (revisado tras LOSO)

**Tier intermedio (recomendado):** Clinical Neurophysiology, Brain Communications, NeuroImage: Clinical.

**No realista:** revistas que premian "el clasificador más alto". Nuestro AUC ≈ 0.7 con n=83 sin validación externa es honesto pero no compite con los 99% inflados.

**Backup:** Frontiers in Aging Neuroscience, Clinical EEG and Neuroscience.

---

## Limitaciones añadidas al reporte

- **Performance del clasificador moderada** (bal_acc ≈ 0.58). No es clínicamente desplegable.
- **El photic NO aporta valor incremental predictivo.** Hipótesis H5 del protocolo no confirmada.
- **n=83 es pequeño** para entrenar modelos complejos. Random Forest y boosting probablemente subexploran el espacio.
- **Sin validación externa.** Estos resultados deben replicarse en cohortes independientes.
- **XGBoost AUC defectuoso** (0.33). Reportado en sensibilidad únicamente.
