# Auditoría de datasets — ds006036 y ds004504

Fecha de auditoría: 2026-05-12. Fuentes: README/JSON crudos de los repos OpenNeuroDatasets en GitHub, paper descriptor MDPI Data 10(5):64, búsquedas Web.

## 1. Verdaderos parámetros del dataset (verificado contra archivos crudos)

| Variable | ds006036 (fotostimulación, ojos abiertos) | ds004504 (reposo, ojos cerrados) |
|---|---|---|
| Sujetos totales | 88 | 88 (MISMOS sujetos, IDs alineados) |
| AD (grupo A) | 36 | 36 |
| CN (grupo C) | 29 | 29 |
| FTD (grupo F) | 23 | 23 |
| Canales | 19 (10-20) + A1/A2 mastoides | Idem |
| Frec. muestreo | 500 Hz | 500 Hz |
| Equipo | Nihon Kohden EEG 2100 | Idem |
| Filtro pasabandas grabación | 0.5–70 Hz (analógico) | Idem |
| Filtro derivados | Butterworth 0.5–45 Hz | Butterworth 0.5–45 Hz |
| Referencia derivados | A1-A2 (linked mastoid) | A1-A2 |
| Limpieza derivados | ASR (SD=15, ventana 0.5s) + ICA + ICLabel (eye/jaw) | ASR (SD=17) + ICA + ICLabel |
| BIDS Version | 1.8.0 | 1.2.1 (más viejo) |
| Duración media AD | 4.86 min (rango 1.30–8.77) | 13.5 min (rango 5.1–21.3) |
| Duración media FTD | 4.42 min (rango 1.25–10.05) | 12.0 min (rango 7.9–16.9) |
| Duración media CN | 6.43 min (rango 3.17–9.17) | 13.8 min (rango 12.5–16.5) |
| Aprobación ética | AHEPA Thessaloniki, protocolo 142/12-04-2023 | Mismo |
| Licencia | CC0 | CC0 |

## 2. Demografía (extraída directamente del participants.tsv)

| Grupo | n | M / F | Edad media ± SD (rango) | MMSE media ± SD (rango) |
|---|---|---|---|---|
| AD | 36 | 12 / 24 | 66.4 ± 7.9 (49–79) | 17.8 ± ~5 (4–23) |
| CN | 29 | 17 / 12 | 67.9 ± 5.4 (57–78) | 30 (todos) |
| FTD | 23 | 13 / 10 | 63.6 ± 8.2 (44–78) | 22.2 ± ~2.4 (18–27) |

### Confounders demográficos detectados
- **Sexo desbalanceado entre grupos.** AD es 67% mujeres; CN es 59% hombres; FTD es 57% hombres. Si no se ajusta, un modelo podría aprender “sexo” en lugar de “grupo”.
- **Edad relativamente similar entre grupos** (media 63–68), pero hay outliers jóvenes: AD sub-028 (49 años), AD sub-029 (53), FTD sub-076 (44). Probables casos de inicio temprano. Reportar y analizar sensibilidad.
- **MMSE perfectamente discriminante CN vs AD.** Todos los CN tienen MMSE=30 (techo). AD tiene MMSE 4–23 (cero solapamiento). Esto convierte a MMSE en una variable “fugaz”: si se incluye como feature, el modelo está aprendiendo MMSE, no EEG. **Decisión obligada: MMSE NO va como feature en modelos predictivos de diagnóstico. Solo va como (a) descriptor de severidad, (b) variable de validación de asociación post-hoc, (c) covariable para análisis dentro de AD (relación features–MMSE).**
- **MMSE AD vs FTD parcialmente solapado** (18–23 común). Aquí MMSE NO discrimina perfecto, lo cual hace que la pregunta interesante sea AD-vs-FTD, no CN-vs-AD.

## 3. Eventos del task `photomark` (verificado del JSON de definición + events.tsv de 3 sujetos)

**Códigos válidos:**
- `PHOTO 5Hz`, `PHOTO 10Hz`, `PHOTO 15Hz`, `PHOTO 20Hz` — onset del bloque de estimulación a esa frecuencia.
- `Photo/HV mark` — pulso de sincronía hardware por cada destello (cada 0.2 s en 5 Hz, 0.1 s en 10 Hz, etc.).
- `open eyes`, `closed eyes`, `eye movement` — anotaciones del estado ocular.

**Observaciones críticas tras inspeccionar eventos reales:**
- **Solo 4 frecuencias en eventos:** 5, 10, 15, 20 Hz. El README menciona “y en algunos casos hasta 30 Hz” pero el archivo de definición de eventos solo codifica 5–20 Hz. **No hay PHOTO 25Hz ni PHOTO 30Hz como códigos.** Cualquier estimulación a >20 Hz, si existe, está dentro del bloque 20 Hz como Photo/HV marks adicionales o no está marcada.
- **Cada bloque PHOTO XHz dura aproximadamente 18–22 segundos.** Total photic activo ≈ 80–100 segundos por sujeto.
- **El estado ocular CAMBIA dentro de los bloques de fotostimulación.** Ejemplo sub-001: PHOTO 5Hz arranca a 3.79s; “open eyes” a 6.17s (2.4s después); “closed eyes” a 10.05s (4s de ojos abiertos); luego PHOTO 10Hz a 23.84s. Esto implica que el “EEG ojos abiertos con fotostimulación” real es solo ~4 segundos por frecuencia por sujeto. El resto del bloque la persona tiene ojos cerrados.
- **El título del dataset (“open-eyes”) es engañoso.** El protocolo es híbrido: fotostimulación se hace tanto con ojos abiertos como cerrados, alternando. Esto es realmente lo clínicamente estándar (estimulación fótica intermitente con apertura/cierre).
- **Eye_movement events** existen y deben usarse para rechazo de épocas, no como condición experimental.
- **Inicio del registro:** El primer evento en algunos sujetos llega a 1.2–6.5 s. Hay segmento inicial sin estimulación. Útil como “baseline” preestímulo.
- **Conteo de eventos por sujeto** (3 muestras inspeccionadas): sub-001 (AD) 535 eventos en 322 s; sub-037 (CN) 533 eventos en 549 s; sub-066 (FTD) 696 eventos en 310 s. Densidad de eventos similar; duración total variable.

## 4. Validación BIDS

- ds006036: BIDS v1.8.0 declarado. El usuario reportó “88 errores” en el validador OpenNeuro. No pude reproducir el reporte exacto sin correr el validador local; debemos correr `bids-validator` o `deepvalidate` en MNE-BIDS sobre la copia descargada antes de cualquier análisis.
- ds004504: BIDS v1.2.1 (versión muy antigua). Probablemente también arroje warnings con validadores modernos.
- **Decisión:** correr `bids-validator` y documentar errores reales. Decidir cuáles son bloqueantes (estructura de archivos) vs cosméticos (campos faltantes en sidecars). La mayoría suelen ser cosméticos y no afectan el análisis.

## 5. Derivados disponibles

- ds006036/derivatives/eeglab — versión preprocesada con filtro + A1-A2 + ASR + ICA. Útil como punto de partida, pero **decisión:** usar **datos crudos** y reproducir el pipeline en MNE-Python, porque:
  1. ASR con SD=15 es agresivo y puede borrar la respuesta fótica si está mal calibrado.
  2. ICLabel automático puede rechazar componentes occipitales legítimos confundiéndolos con artefactos oculares.
  3. Replicabilidad del pipeline es una contribución metodológica.
  4. Si los derivados ya están limpios, alguien podría replicar otros papers viendo solo derivados; nosotros queremos control total.
- Plan: replicar el pipeline en MNE-Python como pipeline primario; usar los derivados EEGLAB como **análisis de sensibilidad** para mostrar robustez.

## 6. Subject matching ds004504 ↔ ds006036

Verificado: sub-001 en ambos datasets es la misma persona (F, 57 años, grupo A, MMSE 16). Las IDs corresponden 1:1. Esto habilita análisis **dentro-de-sujeto** comparando reposo vs fotostimulación, lo cual reduce ruido entre-sujetos y es la base de nuestra ventaja metodológica.

## 7. Citas del propio dataset

ds006036/dataset_description cita explícitamente:
1. El paper descriptor original (ds004504): Miltiadous et al. 2023 Data 8(6):95.
2. DICE-net (Miltiadous et al. 2023, IEEE Access): primer modelo ML aplicado por el mismo grupo.

ds006036 NO cita aún ningún paper específico sobre fotostimulación. Es nicho abierto.
