"""Fiabilidad del índice de arrastre con todos los sujetos (decisión D8, 10-12-2026).

Usa el espectro de cada época de 2 s de la región posterior que guardó 01_procesar_eeg.py (pipeline principal).
El índice de un sujeto se calcula, como en pipeline_photic.features_spectral, sobre el espectro promedio de sus
épocas limpias; aquí se comprueba primero que el promedio de las épocas guardadas reproduce ese índice.

Dos estimaciones.
  1. Mitades (lo planeado). Para cada sujeto con al menos dos épocas, las épocas se reparten en pares e impares,
     se calcula el índice en cada mitad y se correlacionan las mitades entre sujetos. La corrección de
     Spearman-Brown, 2r/(1 + r), da la fiabilidad del índice con todas las épocas. El IC del 95 % de r sale de la
     transformación z de Fisher y se lleva a la escala de Spearman-Brown. También se da un IC por bootstrap de
     sujetos y la versión con mitades primera y segunda, que fue la del análisis anterior.
  2. Componentes de varianza (teoría de la generalizabilidad). Con el índice de cada época sola, en escala log,
     se separa la varianza entre sujetos de la varianza entre épocas del mismo sujeto (ANOVA de una vía con grupos
     desiguales). El ICC de una época y su proyección a k épocas, kICC / (1 + (k - 1) ICC), dicen cuánta señal
     individual hay y cuántas épocas harían falta para llegar a 0,75. El IC sale de un bootstrap de sujetos.
Se reporta en escala log (la que corresponde a un cociente) y en la escala original.

Uso, desde la raíz del repositorio:
  python reanalysis/05_fiabilidad.py
"""
import os

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
DER = os.path.join(AQUI, 'derivados')
RES = os.path.join(AQUI, 'resultados')
VAR = 'ica_regla'
N_BOOT = 5000
rng = np.random.default_rng(20261210)


def indice(psd, freqs, f):
    """El mismo cálculo de pipeline_photic.features_spectral (pico en f frente a la mediana de f ± 2 Hz sin ± 0,5 Hz)."""
    ip = np.argmin(np.abs(freqs - f))
    m = (freqs >= f - 2) & (freqs <= f + 2) & (np.abs(freqs - f) > 0.5)
    return psd[..., ip] / np.median(psd[..., m], axis=-1)


def spearman_brown(r):
    return 2 * r / (1 + r)


def mitades(datos, freqs, f, modo, log):
    filas = []
    for sub, ep in datos.items():
        if len(ep) < 2:
            continue
        if modo == 'pares_impares':
            a, b = ep[0::2], ep[1::2]
        else:
            h = len(ep) // 2
            a, b = ep[:h], ep[h:]
        x, y = indice(a.mean(axis=0), freqs, f), indice(b.mean(axis=0), freqs, f)
        filas.append((sub, np.log(x) if log else x, np.log(y) if log else y))
    d = pd.DataFrame(filas, columns=['sub', 'a', 'b'])
    n = len(d)
    r = np.corrcoef(d.a, d.b)[0, 1]
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    li, ls = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    rho = d[['a', 'b']].rank().corr().iloc[0, 1]
    boot = []
    for _ in range(N_BOOT):
        i = rng.integers(0, n, n)
        rb = np.corrcoef(d.a.values[i], d.b.values[i])[0, 1]
        boot.append(spearman_brown(rb))
    bl, bh = np.nanpercentile(boot, [2.5, 97.5])
    t = r * np.sqrt((n - 2) / (1 - r ** 2))
    from scipy.stats import t as tdist
    p = 2 * tdist.sf(abs(t), n - 2)
    return dict(n=n, r=r, r_li=li, r_ls=ls, p=p, icc_sb=spearman_brown(r), icc_sb_li=spearman_brown(li),
                icc_sb_ls=spearman_brown(ls), icc_sb_boot_li=bl, icc_sb_boot_ls=bh, spearman_rho=rho, sb_rho=spearman_brown(rho))


def icc_anova(valores, grupos):
    """ICC(1) de una vía con grupos desiguales (estimador de ANOVA con n0)."""
    g = pd.Series(valores).groupby(grupos)
    k, N = g.ngroups, len(valores)
    ni = g.size().values
    media = np.mean(valores)
    ssb = np.sum(ni * (g.mean().values - media) ** 2)
    ssw = np.sum((pd.Series(valores) - g.transform('mean').values) ** 2)
    msb, msw = ssb / (k - 1), ssw / (N - k)
    n0 = (N - np.sum(ni ** 2) / N) / (k - 1)
    s2b = max((msb - msw) / n0, 0.0)
    return s2b / (s2b + msw)


def componentes(datos, freqs, f, log):
    subs = [s for s, ep in datos.items() if len(ep) >= 1]
    vals, ids = [], []
    for s in subs:
        v = indice(datos[s], freqs, f)
        vals += list(np.log(v) if log else v)
        ids += [s] * len(v)
    vals, ids = np.array(vals), np.array(ids)
    icc1 = icc_anova(vals, ids)
    por = {s: vals[ids == s] for s in subs}
    boot = []
    for _ in range(N_BOOT // 5):
        elegidos = rng.choice(subs, len(subs), replace=True)
        v = np.concatenate([por[s] for s in elegidos])
        g = np.concatenate([[f'{j}'] * len(por[s]) for j, s in enumerate(elegidos)])
        boot.append(icc_anova(v, g))
    li, ls = np.percentile(boot, [2.5, 97.5])
    k_med = float(np.median([len(datos[s]) for s in subs]))
    proy = lambda icc, k: k * icc / (1 + (k - 1) * icc)
    k75 = np.inf if icc1 <= 0 else 0.75 * (1 - icc1) / (icc1 * 0.25)
    return dict(sujetos=len(subs), epocas=len(vals), icc_1_epoca=icc1, icc_1_li=li, icc_1_ls=ls, k_mediana=k_med,
                icc_k_mediana=proy(icc1, k_med), icc_k_li=proy(li, k_med), icc_k_ls=proy(ls, k_med),
                epocas_para_075=k75)


def main():
    os.makedirs(RES, exist_ok=True)
    z = np.load(os.path.join(DER, 'epocas_post_fotica.npz'))
    freqs = z['freqs']
    feats = pd.read_csv(os.path.join(DER, f'features_fotica_{VAR}.csv')).set_index('sub_id')
    print('Comprobación: índice recalculado desde las épocas guardadas frente al de features_fotica_ica_regla.csv')
    for f in (5, 10, 15, 20):
        d = []
        for s in feats.index:
            k = f'{VAR}/{s}/{f}Hz'
            if k in z.files and pd.notna(feats.at[s, f'post_{f}Hz_di']):
                d.append(abs(indice(z[k].astype(float).mean(axis=0), freqs, f) / feats.at[s, f'post_{f}Hz_di'] - 1))
        print(f'  {f} Hz: {len(d)} sujetos, diferencia relativa máxima {max(d):.1e}')
    filas = []
    for cond, f in [('5Hz', 5), ('10Hz', 10), ('15Hz', 15), ('20Hz', 20), ('nostim', 10)]:
        datos = {s: z[f'{VAR}/{s}/{cond}'].astype(float) for s in feats.index if f'{VAR}/{s}/{cond}' in z.files}
        for log in (True, False):
            for modo in ('pares_impares', 'primera_segunda'):
                filas.append(dict(condicion=cond, frecuencia=f, escala='log' if log else 'original', metodo=f'mitades, {modo}',
                                  **mitades(datos, freqs, f, modo, log)))
            filas.append(dict(condicion=cond, frecuencia=f, escala='log' if log else 'original', metodo='componentes de varianza',
                              **componentes(datos, freqs, f, log)))
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(RES, 'fiabilidad.csv'), index=False)
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 30)
    cols_m = ['condicion', 'escala', 'metodo', 'n', 'r', 'r_li', 'r_ls', 'p', 'icc_sb', 'icc_sb_li', 'icc_sb_ls',
              'icc_sb_boot_li', 'icc_sb_boot_ls', 'spearman_rho', 'sb_rho']
    print('\nMitades')
    print(res[res.metodo.str.startswith('mitades')][cols_m].round(3).to_string(index=False))
    cols_c = ['condicion', 'escala', 'sujetos', 'epocas', 'icc_1_epoca', 'icc_1_li', 'icc_1_ls', 'k_mediana', 'icc_k_mediana',
              'icc_k_li', 'icc_k_ls', 'epocas_para_075']
    print('\nComponentes de varianza')
    print(res[res.metodo == 'componentes de varianza'][cols_c].round(3).to_string(index=False))


if __name__ == '__main__':
    main()
