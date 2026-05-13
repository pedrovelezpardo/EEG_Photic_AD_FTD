# Resultados intermedios — Pipeline minimal sobre n=76 sujetos

**Fecha:** 2026-05-12. **Sujetos procesados:** 76 de 88 (86%).
**Pipeline:** filtro pasabandas 1-45 Hz + notch 50 Hz + segmentación por bloque fótico × estado ocular + rechazo de épocas por amplitud (umbral 150 µV) + cálculo de features espectrales. **SIN ICA todavía**, sin interpolación de canales malos. Es la "primera radiografía honesta" de los datos.

## Distribución muestral
| Grupo | n procesado | n esperado total | Sex (M/F) | Edad (μ±SD) | MMSE (μ±SD) |
|-------|------|---------|-----------|-------------|-------------|
| CN (controles) | 27 | 29 | 17/10 | 67.3 ± 5.0 | 30.0 ± 0.0 |
| AD | 32 | 36 | 10/22 | 66.6 ± 7.4 | 17.7 ± 4.7 |
| FTD | 17 | 23 | 9/8 | 63.5 ± 6.7 | 22.2 ± 2.9 |

**Confounders detectados:**
- Edad balanceada entre grupos (Kruskal-Wallis p=0.27).
- **Sexo desbalanceado significativamente** (χ² p=0.046): AD es 69% mujeres, CN 37%, FTD 47%. Requiere ajuste en modelos finales.
- MMSE separa CN (techo) de AD (severos) y FTD (intermedios).

## Hallazgo principal: Driving Index a 10 Hz, canales posteriores, ojos cerrados

| Grupo | Media DI a 10 Hz | Reducción vs CN |
|-------|-----------------|-----------------|
| CN | 9.41 | — |
| AD | 3.85 | -59% |
| FTD | 3.33 | -65% |

**Tamaños de efecto (Hedges' g):**
- AD vs CN: **g = -0.75 (grande)**, U=203, p=0.041 ✓
- CN vs FTD: g = 0.73 (grande), U=226, p=0.061 (tendencia)
- AD vs FTD: g = 0.16 (nulo), U=213, p=0.95

**Kruskal-Wallis omnibus:** H=5.31, p=0.070 (tendencia).

## Interpretación honesta

1. **La hipótesis principal (H1/H2) está respaldada en dirección y magnitud.** El driving index posterior a 10 Hz es reducido ~60% en pacientes con demencia comparado con controles.

2. **AD y FTD muestran reducción equivalente del driving fótico a 10 Hz** (3.85 vs 3.33, g=0.16). Esto contradice la predicción inicial de "FTD intermedio o preservado" y sugiere un mecanismo común de degradación de la respuesta visual posterior, posiblemente por:
   - Disfunción colinérgica (común a AD y FTD).
   - Hipo-conectividad posterior-temporal subclínica.
   - Alteración del ritmo alfa de base.
   
   Si se confirma con n=88 + ajustes, **es un hallazgo nuevo y publicable.**

3. **El efecto NO es uniforme a través de frecuencias.** A 5 Hz hay una tendencia más débil, a 15 y 20 Hz el patrón se difumina. Esto sugiere especificidad en banda alfa.

## Limitaciones del análisis intermedio

- Falta n=12 sujetos (mayormente FTD: 6 faltantes, AD: 4, CN: 2).
- **Sin ICA**, las estimaciones pueden contener residuos de artefactos.
- **Sin ajuste por sexo**: dada la asimetría detectada, el efecto observado podría estar parcialmente inflado por el sesgo de sexo.
- **Comparaciones múltiples sin corrección formal**: 3 frecuencias × 3 comparaciones pairwise = 12 tests. Con corrección Bonferroni (α=0.004), AD vs CN ya no es significativo. Por eso el plan final usa FDR sobre modelos mixtos.
- **n=17 en FTD limita el poder** para detectar efectos en ese grupo.

## Próximos pasos

1. Completar descarga de los 12 sujetos faltantes.
2. Implementar ICA y rechazo de canales malos (pipeline completo del Paso 4).
3. Análisis estadístico formal: modelos lineales mixtos con ajuste por edad, sexo, duración limpia analizable, y MMSE solo en análisis intra-grupo.
4. Análisis de conectividad (wPLI) — todavía no implementado.
5. Validación cruzada por sujeto (LOSO) para el componente predictivo.
6. Sumar dataset de reposo (ds004504) para análisis de valor incremental.
