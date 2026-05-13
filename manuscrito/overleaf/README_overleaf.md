# Paquete Overleaf — Cómo usarlo

Este paquete contiene el manuscrito completo en LaTeX listo para Overleaf, con citaciones en **estilo Vancouver** (números en superíndice, ordenadas por aparición).

## Contenido

| Archivo | Descripción |
|---------|-------------|
| `main.tex` | Manuscrito principal con secciones, tablas y placeholders de figuras. |
| `references.bib` | Bibliografía BibTeX con 32 entradas. |
| `README_overleaf.md` | Este archivo. |

## Pasos para subirlo a Overleaf

### Opción A — Proyecto nuevo desde cero

1. Entra a [Overleaf](https://www.overleaf.com) y haz clic en **New Project → Upload Project**.
2. Sube como ZIP los tres archivos (`main.tex`, `references.bib`, y los PNG de las figuras).
3. Overleaf detecta automáticamente `main.tex` como entrada principal.
4. Configura el compilador: **Menu → Compiler → pdfLaTeX**. **Bibliografía → BibTeX**.
5. Asegúrate de que el estilo `vancouver.bst` esté disponible. Overleaf lo trae por defecto en su paquete `biblatex-vancouver`. Si no compila, ver "Solución de errores" abajo.
6. Compila. Las citas saldrán como superíndices numerados y la sección References listará todo en orden de aparición.

### Opción B — Plantilla de revista específica

Si vas a Clinical Neurophysiology, NeuroImage Clinical o Brain Communications, primero descarga la plantilla del journal en Overleaf (search "Clinical Neurophysiology template", etc.), luego:

1. Reemplaza el cuerpo de `main.tex` de la plantilla por el contenido de este archivo entre `\begin{document}` y `\end{document}`.
2. Copia `references.bib` al directorio raíz del proyecto.
3. Ajusta `\bibliographystyle{...}` según lo que pida la plantilla (la mayoría aceptan `vancouver` o `unsrtnat`).

## Figuras a subir

Sube estos archivos PNG al directorio raíz del proyecto Overleaf:

| Placeholder en main.tex | Archivo a subir | Ubicación local |
|-------------------------|-----------------|-----------------|
| `fig:main` (Figure 1) | `fig11_hallazgos_finales.png` | `figuras/` del proyecto |
| `fig:lmer_marginal` (Figure 2) | `fig_lmer_di_por_freq.png` | `analysis_lme4_R/` |
| `fig:loso_comparison` (Figure 3) | `fig12_loso_comparison.png` | `figuras/` |
| `fig:perm` (Figure 4) | `fig14_permutation_distribution.png` | `figuras/` |

**Tras subir los PNG**, reemplaza en `main.tex` cada `\fbox{...}` con:
```latex
\includegraphics[width=\textwidth]{fig11_hallazgos_finales.png}
```
(idem para las otras 3 figuras).

## Estilo Vancouver — detalles técnicos

El archivo usa:
```latex
\usepackage[super,numbers,sort&compress]{natbib}
\bibliographystyle{vancouver}
```

Esto produce:
- **Citas en texto:** superíndices numerados ej.: `...sistemática meta-análisis^{2}.`
- **Múltiples citas:** se compactan automáticamente ej.: `^{4-7}` en lugar de `^{4,5,6,7}`.
- **Lista de referencias:** ordenada por orden de aparición, no alfabética.
- **Formato:** autor(es), título, revista, vol(num), año, páginas, DOI.

## Solución de errores comunes

### "Cannot find bibliography style file 'vancouver.bst'"

Overleaf trae `vancouver.bst` por defecto. Si no funciona, alternativas:

```latex
\bibliographystyle{unsrtnat}  % numerado, sin orden alfabético, formato similar
```

O instala manualmente `vancouver.bst` desde CTAN.

### "Citation undefined"

Verifica que:
1. La key del BibTeX (ej. `urso2025`) coincide exactamente con la del `\cite{}`.
2. Has compilado en orden: pdfLaTeX → BibTeX → pdfLaTeX → pdfLaTeX. Overleaf normalmente lo hace solo si activas "Recompile from scratch".

### "Author year shown instead of number"

Verifica que la línea sea:
```latex
\usepackage[super,numbers,sort&compress]{natbib}
```
Si dice `authoryear` en lugar de `numbers`, cámbiala.

## Citas pendientes de verificación

Algunas entradas en `references.bib` tienen `note = {Verify DOI...}` o `note = {Verify author list}`. Antes de submitir, verifica esos campos con Scopus o el publisher original. Los marqué porque mi búsqueda en Scopus no me dio el detalle completo (autor list, número exacto de páginas, DOI, etc.).

**Lista de entradas a verificar:**
- `lancet2024burden` — author list y DOI.
- `frontiersAging2025review` — author list.
- `walter1949` — referencia histórica, buscar el original.
- `pakhomov1998` — exact citation completa.
- `neurofusionnet2025` — author list.
- `scireports2026connectivity` — author list.
- `saeb2021loso` — verify exact authors and pages.

## Antes de submission

- [ ] Reemplazar `[To complete]` en Funding y Author contributions.
- [ ] Confirmar nombres y afiliaciones de coinvestigadores.
- [ ] Subir las 4 figuras PNG y reemplazar `\fbox{...}` por `\includegraphics{...}`.
- [ ] Verificar las 7 entradas BibTeX marcadas para revisar.
- [ ] Compilar 2 veces (pdfLaTeX → BibTeX → pdfLaTeX → pdfLaTeX) para que las citas se resuelvan correctamente.
- [ ] Quitar `\usepackage{lineno}` y `\linenumbers` antes del submission final (solo dejarlos durante revisión).
- [ ] Pasar el manuscrito por Grammarly o servicio similar para chequeo gramatical.
- [ ] Pedir lectura final al neuropsicólogo y a los dos coinvestigadores.

## Conversión a Word si la revista lo requiere

Si una revista pide DOCX en vez de PDF/LaTeX:

1. Compila a PDF en Overleaf.
2. Usa Pandoc: `pandoc main.tex -o manuscrito.docx --bibliography=references.bib --csl=vancouver.csl`
3. O usa el convertor de Overleaf en el menú "Download → Word".

