# Mapa de literatura — qué se ha hecho con ds004504 y ds006036, y hueco identificado

## A. Papers que usaron ds004504 (EEG reposo, ojos cerrados)

El dataset está SATURADO. Hay como mínimo:

1. **DICE-net (Miltiadous et al. 2023, IEEE Access).** Convolution-transformer. Primer paper del propio grupo creador del dataset.
2. **TCN+LSTM con XAI (Frontiers in Medicine 2025).** Reportan 99.7% binario y 80.34% multiclase. Accuracy 99.7% en 88 sujetos es estadísticamente sospechoso → posible fuga de datos a nivel época.
3. **Ensemble learning con wavelets (LightGBM)** — Reportan >95% binario, >90% multiclase.
4. **Stacked ensemble con conectividad funcional (Scientific Reports 2026).** AUC 81.8% AD-vs-CN, 71.4% FTD-vs-CN. Estos números, más modestos, son probablemente más realistas.
5. **EEG por lóbulos (Cognitive Computation 2025).** CNN sobre espectrogramas. Parietal mejor para FTD (95.7%), AD (92.3%).
6. **EEGNetv4 con federated learning (PMC 2025).** Privacy-preserving.
7. **ADNET 1D-CNN feature fusion (2025).**
8. **Multi-feature fusion en reposo (Frontiers in Neuroscience 2023).**
9. **Graph Discrete Fourier Transform (medRxiv 2023).**
10. **AI-driven framework (Scientific Reports 2026).**

Patrón observado: accuracies 90–99% son habituales pero muchas no validan a nivel sujeto. El paper más creíble (Sci Reports 2026) reporta AUC ~80% con CV apropiada.

## B. Papers que usaron ds006036 (fotostimulación)

**Solo uno claro a la fecha de búsqueda (12-may-2026):**

1. **NeuroFusionNet (Scientific Reports 2025/2026, s41598-025-28070-x).** Hybrid 1D-CNN + handcrafted features (spectral, statistical, wavelet, entropy). Validan sobre tres datasets: ds004504, ds006036, y un dataset OSF. Reportan macro-F1 = 0.94. **CRÍTICO: tratan ds006036 como simple “eyes-open EEG”, no usan la estructura de eventos de fotostimulación.** Comparan reposo vs ojos abiertos sin explotar la respuesta fótica.

Otros papers que aparecen en búsqueda son del mismo grupo creador (paper descriptor MDPI Data 10(5):64) sin análisis original.

## C. Literatura clásica sobre photic driving en demencia

- **Wada Y et al. 1989** (Neurology). Cuantificación de photic driving en demencia con EEG normal.
- **Politoff et al. 1992** (Electroencephalogr Clin Neurophysiol). Decreased alpha bandwidth responsiveness to photic driving in AD.
- **Pakhomov SVS et al. 1998** (Clin Electroencephalogr). Reduced interhemispheric coherence in AD durante reposo y photic stimulation.
- **Rodríguez et al. 2002** (Clin Neurophysiol). Coherence at harmonics (10, 20 Hz) reducida en AD comparado con envejecimiento normal.
- **Krylova M et al. 2021** (Entropy). Brain dynamics altered by photic stimulation in AD/MCI.
- **Frontiers Aging Neurosci 2025** (review). qEEG biomarkers in AD/MCI.
- **Medscape EEG in Dementia.** FTD typically NORMAL EEG; AD/DLB show profound abnormalities. **Esta asimetría AD-vs-FTD es el punto de apoyo biológico de nuestra estrategia.**
- **Systematic review medRxiv 2024.** Electrophysiological markers for differential dx of AD/FTD/DLB.

## D. Photic driving / SSVEP / 40 Hz flicker (literatura adyacente con priors fuertes)

- **40 Hz gamma flicker (Sci Reports 2024).** Iaccarino, Tsai et al — gamma entrainment puede modular pathology en modelos de AD. NO es nuestra contribución directa pero conecta con la importancia clínica.
- **Optimal flicker frequency for gamma entrainment (Sci Reports 2021).** Confirma 38–42 Hz como banda óptima. Nuestro dataset solo llega a 20 Hz; estaremos limitados al rango alpha/beta.

## E. Hueco identificado (publishable contribution)

1. **NeuroFusionNet desperdició la estructura fótica.** No reportaron respuesta SSVEP/photic driving por frecuencia.
2. **Ningún paper hasta ahora ha caracterizado fenotípicamente AD vs FTD vs CN usando photic driving + reposo en los mismos sujetos.** Existe ds004504 muy estudiado en reposo, y ds006036 con estímulo fótico, ambos con los mismos 88 sujetos. Esta arquitectura cruzada NO se ha explotado.
3. **La pregunta biológica “¿photic driving diferencia AD de FTD?”** está soportada por literatura clásica (AD pierde driving, FTD lo conserva) pero no se ha probado en una cohorte uniforme con métodos modernos (wPLI, no coherencia clásica) y validación cruzada por sujeto.
4. **El valor incremental del estímulo fótico SOBRE el reposo** para clasificación AD/FTD/CN no ha sido cuantificado. Si el reposo ya está saturado con 80–99% accuracy, la pregunta es: ¿qué AÑADE el bloque fótico? Y, más interesante: ¿en qué subgrupos clínicos (e.g., FTD mal clasificado por reposo) ayuda más?
