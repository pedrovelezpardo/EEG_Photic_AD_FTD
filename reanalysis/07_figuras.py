"""Figuras del artículo, dibujadas con los datos de cada participante (10-12-2026).

Reemplazan las figuras de la versión 1.0 del repositorio (etiqueta v1.0-submission), que salían de
code/generate_figures.py con valores simulados a partir de medias y DE (ver la historia de versiones del README). Aquí cada punto es un participante o una
cifra calculada por 03_modelos.R, 04_clasificacion.py o 05_fiabilidad.py; no hay nada escrito a mano ni simulado.

  Figura 1. Índice de arrastre por grupo y frecuencia: cada participante y la media geométrica estimada por el
            modelo mixto en escala log, con su IC del 95 % (resultados/medias_marginales_log.csv).
  Figura 2. Índice a 10 Hz con ojos cerrados sin estímulo y durante el tren de 10 Hz, pareado por participante.
  Figura 3. Espectro posterior promedio por grupo (log10 µV²/Hz, 5-15 Hz) sin estímulo y durante el tren de 10 Hz,
            con los bins de referencia del índice a 10 Hz sombreados.
  Figura 4. Fiabilidad por mitades (épocas pares e impares) del log del índice en cada frecuencia.
  Figura 5. Exactitud balanceada LOSO con IC del 95 % por conjunto de características y modelo.

Uso, desde la raíz del repositorio, después de 03, 04 y 05:
  python reanalysis/07_figuras.py [derivados resultados figuras]
Salida: PDF vectorial (Arial incrustada como Type 42), TIFF de 600 ppp con LZW y una vista previa PNG de cada figura.
No se exporta EPS porque PostScript no admite las transparencias de los puntos.
"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True   # importlib no deja __pycache__ en la carpeta de los scripts

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
DER = os.path.join(AQUI, 'derivados')
RES = os.path.join(AQUI, 'resultados')
FIG = os.path.join(AQUI, 'figuras')
if len(sys.argv) == 4:
    DER, RES, FIG = sys.argv[1:4]


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ek = cargar('estilo_kit', os.path.join(AQUI, 'kit', 'estilo_kit.py'))   # copia congelada (kit/VERSION.txt)
fiab = cargar('fiabilidad', os.path.join(AQUI, '05_fiabilidad.py'))
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import ticker as mticker  # noqa: E402

ek.aplicar_estilo(base=8)
GRUPOS = ['CN', 'AD', 'FTD']
COLOR = {'CN': ek.GRIS, 'AD': ek.AZUL, 'FTD': ek.VERDE}
NOMBRE = {'A': 'AD', 'C': 'CN', 'F': 'FTD'}
FRECS = (5, 10, 15, 20)
VAR = 'ica_regla'
rng = np.random.default_rng(20261210)   # solo para separar los puntos en horizontal


def guardar(fig, nombre):
    rutas = ek.guardar_figura(fig, nombre, carpeta=FIG, formatos=('pdf', 'tiff'), idioma='en')
    plt.close(fig)
    print(f'{nombre}: ' + ', '.join(os.path.basename(r) for r in rutas))


def eje_log(ax, marcas=(0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100)):
    ax.set_yscale('log')
    ax.yaxis.set_major_locator(mticker.FixedLocator(marcas))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:g}'))
    ax.yaxis.set_minor_locator(mticker.NullLocator())


def figura_1(fot, mm):
    fig, ax = plt.subplots(figsize=ek.tamano(190, 85))
    desp = {'CN': -0.26, 'AD': 0.0, 'FTD': 0.26}
    for i, f in enumerate(FRECS):
        for g in GRUPOS:
            v = fot.loc[fot.grupo == g, f'post_{f}Hz_di'].dropna().values
            x = i + desp[g] + rng.uniform(-0.07, 0.07, len(v))
            ax.scatter(x, v, s=7, color=COLOR[g], alpha=0.45, linewidths=0)
            e = mm[(mm.group_label == g) & (mm.freq_f.astype(str) == str(f))]
            if len(e):
                ax.errorbar(i + desp[g], e.media_geom.iloc[0], yerr=[[e.media_geom.iloc[0] - e.li.iloc[0]],
                            [e.ls.iloc[0] - e.media_geom.iloc[0]]], fmt='o', color=COLOR[g], mec='black', mew=0.5,
                            ms=4.5, elinewidth=1.2, capsize=2.5, zorder=5)
    ax.axhline(1, color=ek.GRIS, lw=0.6, ls='--', zorder=0)
    ax.set_xticks(range(len(FRECS)), [f'{f} Hz' for f in FRECS])
    ax.set_xlabel('Stimulation frequency')
    ax.set_ylabel('Driving index (log scale)')
    eje_log(ax)
    arriba = ax.get_ylim()[1]
    for g in GRUPOS:
        ax.text(desp[g], arriba, g, color=COLOR[g], ha='center', va='bottom', fontweight='bold')
    guardar(fig, 'Figure_1')


def figura_2(fot):
    fig, axes = plt.subplots(1, 3, figsize=ek.tamano(190, 75), sharey=True)
    for ax, g in zip(axes, GRUPOS):
        d = fot.loc[fot.grupo == g, ['post_nostim_di_10Hz', 'post_10Hz_di']].dropna()
        d = d[(d > 0).all(axis=1)]
        for _, r in d.iterrows():
            ax.plot([0, 1], [r.post_nostim_di_10Hz, r.post_10Hz_di], color=COLOR[g], alpha=0.3, lw=0.5)
        ax.scatter(np.zeros(len(d)), d.post_nostim_di_10Hz, s=6, color=COLOR[g], alpha=0.6, linewidths=0)
        ax.scatter(np.ones(len(d)), d.post_10Hz_di, s=6, color=COLOR[g], alpha=0.6, linewidths=0)
        for j, c in enumerate(['post_nostim_di_10Hz', 'post_10Hz_di']):
            lv = np.log(d[c].values)
            m, se = lv.mean(), lv.std(ddof=1) / np.sqrt(len(lv))
            ax.errorbar(j, np.exp(m), yerr=[[np.exp(m) - np.exp(m - 1.96 * se)], [np.exp(m + 1.96 * se) - np.exp(m)]],
                        fmt='o', color=COLOR[g], mec='black', mew=0.5, ms=4.5, elinewidth=1.2, capsize=2.5, zorder=5)
        ax.axhline(1, color=ek.GRIS, lw=0.6, ls='--', zorder=0)
        ax.set_xticks([0, 1], ['No stimulation', '10 Hz train'])
        ax.set_xlim(-0.4, 1.4)
        ax.set_title(f'{g} (n = {len(d)})', color=COLOR[g], fontweight='bold')
    axes[0].set_ylabel('Driving index at 10 Hz (log scale)')
    eje_log(axes[0])
    guardar(fig, 'Figure_2')


def figura_3(fot, z):
    freqs = z['freqs']
    sel = (freqs >= 5) & (freqs <= 15)
    fig, axes = plt.subplots(1, 2, figsize=ek.tamano(190, 75), sharey=True)
    for ax, cond, titulo in zip(axes, ['nostim', '10Hz'], ['No stimulation', '10 Hz train']):
        etiquetas = []
        for g in GRUPOS:
            esp = []
            for s in fot.loc[fot.grupo == g, 'sub_id']:
                k = f'{VAR}/{s}/{cond}'
                if k in z.files:
                    esp.append(np.log10(z[k].astype(float).mean(axis=0)[sel] * 1e12))   # V²/Hz a µV²/Hz
            if not esp:
                continue
            esp = np.array(esp)
            m, se = esp.mean(axis=0), esp.std(axis=0, ddof=1) / np.sqrt(len(esp))
            ax.fill_between(freqs[sel], m - se, m + se, color=COLOR[g], alpha=0.18, lw=0)
            ax.plot(freqs[sel], m, color=COLOR[g], lw=1.2)
            etiquetas.append([m[-1], f'{g} (n = {len(esp)})', COLOR[g]])
        etiquetas.sort(key=lambda e: e[0])   # separa las etiquetas directas que quedarían montadas
        for i in range(1, len(etiquetas)):
            etiquetas[i][0] = max(etiquetas[i][0], etiquetas[i - 1][0] + 0.11)
        for y, texto, color in etiquetas:
            ax.annotate(texto, (freqs[sel][-1], y), xytext=(3, 0), textcoords='offset points', color=color, va='center',
                        fontweight='bold')
        for a, b in ((8, 9), (11, 12)):
            ax.axvspan(a - 0.25, b + 0.25, color=ek.GRIS_CLARO, alpha=0.5, lw=0, zorder=0)
        ax.set_title(titulo, fontweight='bold')
        ax.set_xlabel('Frequency (Hz)')
        ax.set_xticks([5, 7, 9, 10, 11, 13, 15])
        ax.set_xlim(5, 17.5)
    axes[0].set_ylabel('Posterior PSD (log$_{10}$ µV$^2$/Hz)')
    guardar(fig, 'Figure_3')


def figura_4(fot, z, rf):
    freqs = z['freqs']
    fig, axes = plt.subplots(1, 4, figsize=ek.tamano(190, 62), sharex=True, sharey=True)
    todos = []
    for ax, f in zip(axes, FRECS):
        xs, ys = [], []
        for g in GRUPOS:
            for s in fot.loc[fot.grupo == g, 'sub_id']:
                k = f'{VAR}/{s}/{f}Hz'
                if k not in z.files:
                    continue
                ep = z[k].astype(float)
                if len(ep) < 2:
                    continue
                a = np.log(fiab.indice(ep[0::2].mean(axis=0), freqs, f))
                b = np.log(fiab.indice(ep[1::2].mean(axis=0), freqs, f))
                ax.scatter(np.exp(a), np.exp(b), s=7, color=COLOR[g], alpha=0.7, linewidths=0)
                xs.append(a); ys.append(b)
        todos += xs + ys
        r = rf[(rf.condicion == f'{f}Hz') & (rf.escala == 'log') & (rf.metodo == 'mitades, pares_impares')]
        if len(r):
            r = r.iloc[0]
            ax.text(0.5, 1.01, f'SB {r.icc_sb:.2f} (95% CI {r.icc_sb_li:.2f} to {r.icc_sb_ls:.2f}), n = {int(r.n)}',
                    transform=ax.transAxes, ha='center', va='bottom', fontsize=6.5)
        ax.set_title(f'{f} Hz', fontweight='bold', pad=13)
        ax.set_xlabel('DI, odd epochs')
        ax.grid(False)
    if todos:
        lo, hi = np.exp(min(todos)) * 0.7, np.exp(max(todos)) * 1.4
        for ax in axes:
            ax.plot([lo, hi], [lo, hi], color=ek.GRIS, lw=0.6, ls='--', zorder=0)
            ax.set_xscale('log'); ax.set_yscale('log')
            ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
            for eje in (ax.xaxis, ax.yaxis):
                eje.set_major_locator(mticker.LogLocator(base=10, subs=(1,)))
                eje.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v:g}'))
                eje.set_minor_locator(mticker.NullLocator())
    axes[0].set_ylabel('DI, even epochs')
    for i, g in enumerate(GRUPOS):
        axes[-1].text(1.02, 0.25 - 0.1 * i, g, color=COLOR[g], transform=axes[-1].transAxes, fontweight='bold', va='center')
    guardar(fig, 'Figure_4')


def figura_5(cl):
    nombres = {'LogReg_ElasticNet': 'Elastic net (planned)', 'SVM_RBF': 'SVM-RBF', 'RandomForest': 'Random forest',
               'GradBoost': 'Gradient boosting', 'XGBoost': 'XGBoost'}
    conjuntos = {'rest_only': 'Resting features', 'photic_only': 'Photic features', 'combined': 'Combined'}
    cl = cl[~cl.pca_90.astype(bool)]
    fig, axes = plt.subplots(1, 3, figsize=ek.tamano(190, 70), sharey=True)
    for ax, (fs, titulo) in zip(axes, conjuntos.items()):
        d = cl[cl.features == fs].set_index('model').reindex(list(nombres)).dropna(subset=['bal_acc'])
        x = np.arange(len(d))
        ax.errorbar(x, d.bal_acc, yerr=[d.bal_acc - d.bal_acc_li, d.bal_acc_ls - d.bal_acc], fmt='o', color=ek.AZUL,
                    ms=4, elinewidth=1.1, capsize=2.5)
        ax.axhline(1 / 3, color=ek.GRIS, lw=0.6, ls='--', zorder=0)
        ax.set_xticks(x, [nombres[m] for m in d.index], rotation=40, ha='right')
        ax.set_title(titulo, fontweight='bold')
        ax.set_xlim(-0.6, len(d) - 0.4)
    axes[0].set_ylabel('Balanced accuracy (95% CI)')
    # Etiqueta del azar en el borde derecho del último panel, donde ninguna barra baja hasta la línea (revisado en la vista previa)
    axes[-1].text(axes[-1].get_xlim()[1] - 0.05, 1 / 3, 'Chance', color=ek.GRIS, va='bottom', ha='right', fontsize=6.5)
    guardar(fig, 'Figure_5')


def main():
    os.makedirs(FIG, exist_ok=True)
    fot = pd.read_csv(os.path.join(DER, f'features_fotica_{VAR}.csv'))
    if 'excluido' in fot:
        fot = fot[fot.excluido.isna() | (fot.excluido == '')]
    fot['grupo'] = fot.group.map(NOMBRE)
    mm = pd.read_csv(os.path.join(RES, 'medias_marginales_log.csv'))
    z = np.load(os.path.join(DER, 'epocas_post_fotica.npz'))
    figura_1(fot, mm)
    figura_2(fot)
    figura_3(fot, z)
    rf = os.path.join(RES, 'fiabilidad.csv')
    figura_4(fot, z, pd.read_csv(rf) if os.path.exists(rf) else pd.DataFrame(columns=['condicion', 'escala', 'metodo']))
    cl = os.path.join(RES, 'clasificacion_loso.csv')
    if os.path.exists(cl):
        figura_5(pd.read_csv(cl))
    else:
        print('Figura 5 pendiente: falta clasificacion_loso.csv')


if __name__ == '__main__':
    main()
