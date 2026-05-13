# Análisis de sensibilidad — verificación de robustez

**Fecha:** 13 de mayo de 2026.
**Datos:** features_ica.csv (n=86).

## Theta/Alpha Ratio durante PHOTO 10Hz (hallazgo principal #1)

| Análisis | n | AD vs CN (β [p]) | FTD vs CN (β [p]) |
|----------|---|------------------|-------------------|
| **Principal (todos)** | 80 | **+0.78 [p=0.0015]** ★★ | **+0.59 [p=0.024]** ★ |
| Excluir AD <55 años | 78 | +0.80 [p=0.002] | +0.58 [p=0.029] |
| Excluir FTD <55 años | 77 | +0.77 [p=0.002] | +0.55 [p=0.034] |
| Excluir AD con MMSE<10 (severos) | 77 | +0.85 [p=0.001] | +0.59 [p=0.027] |
| Solo hombres | 38 | +0.88 [p=0.034] | +0.65 [p=0.071] |
| Solo mujeres | 42 | +0.69 [p=0.025] | +0.47 [p=0.230] |
| ≤3 canales malos | 75 | +0.81 [p=0.003] | +0.61 [p=0.027] |
| ≤10 componentes ICA rechazadas | 70 | +0.61 [p=0.004] | +0.56 [p=0.012] |

**Veredicto:** El efecto es **MUY ROBUSTO**. Sobrevive a todas las exclusiones, tanto demográficas como de calidad de señal. Coeficientes β consistentes en el rango +0.6 a +0.9. AD vs CN siempre p<0.05; FTD vs CN p<0.05 excepto en "Solo hombres" y "Solo mujeres" (donde el n se reduce demasiado).

Este es el hallazgo **#1** del paper.

## Driving Index a 10 Hz (hallazgo #2)

| Análisis | n | AD vs CN (β [p]) | FTD vs CN (β [p]) |
|----------|---|------------------|-------------------|
| Principal (todos) | 80 | -5.18 [p=0.092] | -5.69 [p=0.085] |
| Excluir AD <55 años | 78 | -5.00 [p=0.113] | -5.79 [p=0.084] |
| Excluir FTD <55 años | 77 | -4.98 [p=0.111] | -6.13 [p=0.075] |
| Excluir AD MMSE<10 | 77 | -5.18 [p=0.107] | -5.69 [p=0.092] |
| **Solo hombres** | 38 | -9.35 [p=0.136] | -7.34 [p=0.170] |
| **Solo mujeres** | 42 | -0.63 [p=0.817] | -1.80 [p=0.603] |
| ≤3 canales malos | 75 | -4.82 [p=0.147] | -5.29 [p=0.131] |
| ≤10 componentes ICA rechazadas | 70 | -4.88 [p=0.065] | **-6.37 [p=0.024]** ★ |

**Veredicto:** El efecto es **direccional pero frágil** en el OLS simple. Hay un hallazgo de moderación por sexo: en hombres el efecto es ~2x mayor en magnitud (-9 vs -1) pero pierde poder estadístico por n menor. En mujeres el efecto prácticamente desaparece.

**ESTE ES UN HALLAZGO ADICIONAL IMPORTANTE QUE DEBEMOS REPORTAR:** la reducción del driving index a 10 Hz puede estar dominada por hombres con demencia. En mujeres el efecto no se ve.

**Sin embargo**, el modelo lineal mixto (lme4) con interacción grupo × frecuencia SÍ encuentra el efecto significativo (AD×10Hz p=0.004, FTD×10Hz p=0.012). El modelo mixto aprovecha la estructura repeated-measures y controla intra-sujeto, lo que probablemente explica por qué el efecto es más detectable allí.

## Resumen para el paper

| Métrica | Robustez | Cómo reportar |
|---------|----------|---------------|
| Theta/Alpha ratio | Muy robusto | Resultado primario principal |
| DI 10 Hz (OLS) | Frágil, moderado por sexo | Resultado secundario con caveat |
| DI 10 Hz (modelo mixto × frecuencia) | Robusto en el mixto | Resultado primario adicional |
| Alpha slowing (IAF) | Tendencia | Resultado secundario |
| wPLI | Nulo | Reportar como ausencia de efecto |
| Moderación por sexo en DI | Hallazgo exploratorio | Discutir, no enfatizar |

## Interpretación de la moderación por sexo

Tres explicaciones posibles, hay que discutirlas honestamente en el paper:

1. **Real:** las mujeres tienen alfa basal de mayor amplitud, lo que reduce el contraste señal/ruido en el driving index. Hay literatura que muestra que las mujeres tienen ritmos alfa más fuertes.
2. **Confounder:** AD en nuestra muestra es 63% mujeres mientras CN es 37%. Aunque ajustamos por sexo en el modelo, residual confounding es posible.
3. **Estadístico:** con n por subgrupo de sexo × diagnóstico tan pequeño (~5-12), el poder es muy bajo. La diferencia hombres/mujeres podría ser ruido.

**Conclusión:** mencionar la moderación por sexo como hallazgo exploratorio, recomendar replicación con n mayor y análisis estratificado por sexo desde el diseño.
