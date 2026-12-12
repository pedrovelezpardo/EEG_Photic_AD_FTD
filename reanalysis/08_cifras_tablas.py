"""Cifras y tablas del manuscrito, leídas de las salidas de 01 a 06 (10-12-2026).

Ninguna cifra del manuscrito se escribe a mano. Este script lee las tablas de resultados y deja
  resultados/cifras_manuscrito.csv  clave y valor con el formato del texto, por ejemplo «0.40 (95% CI 0.16 to 0.98)»
  resultados/tablas_manuscrito.md   Tablas 1 a 3 del artículo, en Markdown de pandoc
  resultados/tablas_suplemento.md   tablas del suplemento, numeradas S1, S2...
Cada tabla queda también como cifra (TABLA_1, TABLA_S_supuestos...) y su número como TS_<nombre>, para citarla en
el texto sin escribir el número a mano.

Con --rellenar entrada.md salida.md cambia cada {{CLAVE}} por su valor y se detiene si falta alguna. La clave
{{CORREO_CORRESPONDENCIA}} queda igual: la pone el armado del docx, sin que el correo pase por la conversación.

Uso, desde la raíz del repositorio, después de 03, 04, 05 y 06:
  python reanalysis/08_cifras_tablas.py [derivados resultados]
      [--rellenar entrada.md salida.md]
"""
import os
import re
import subprocess
import sys
from importlib import metadata

import numpy as np
import pandas as pd
from scipy import stats

AQUI = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[1:]
RELLENAR = None
if '--rellenar' in ARGS:
    i = ARGS.index('--rellenar')
    RELLENAR = ARGS[i + 1:i + 3]
    del ARGS[i:i + 3]
DER = ARGS[0] if len(ARGS) > 0 else os.path.join(AQUI, 'derivados')
RES = ARGS[1] if len(ARGS) > 1 else os.path.join(AQUI, 'resultados')
PARTICIPANTES = os.path.join(AQUI, '..', 'data', 'openneuro', 'ds006036', 'participants.tsv')
GRUPOS = ['CN', 'AD', 'FTD']
NOMBRE = {'A': 'AD', 'C': 'CN', 'F': 'FTD'}
FRECS = (5, 10, 15, 20)
PARES = [('AD', 'CN'), ('FTD', 'CN'), ('AD', 'FTD')]
MENOS = '−'
C = {}            # cifras del texto
T_MAN, T_SUP = [], {}
# Orden de las tablas en el suplemento (suplemento_array_v1.md); el número S se asigna por este orden.
ORDEN_SUP = ['versiones', 'caracteristicas', 'ojos', 'epocas', 'supuestos', 'escala_original', 'hedges', 'alternativos',
             'sens_log', 'sens_raw', 'H1', 'B1', 'TAR', 'sexo', 'pacientes', 'fiabilidad', 'clasificacion']


# Formato -----------------------------------------------------------------------------------------------------
def num(x, d=2):
    if x is None or pd.isna(x):
        return 'NA'
    s = f'{float(x):.{d}f}'
    if float(s) == 0:
        s = s.lstrip('-')
    return s.replace('-', MENOS)


def pv(p):
    """p con tres decimales; más cifras si el redondeo la llevaría a 0.050 siendo menor."""
    if p is None or pd.isna(p):
        return 'NA'
    if p < 0.001:
        return '< 0.001'
    if 0.0495 <= p < 0.05:
        return f'{p:.4f}'
    return f'{p:.3f}'


def p_txt(p, ajustada=False):
    pre = 'adjusted p' if ajustada else 'p'
    v = pv(p)
    return f'{pre} {v}' if v.startswith('<') else f'{pre} = {v}'


def ic_txt(e, li, ls, d=2):
    return f'{num(e, d)} (95% CI {num(li, d)} to {num(ls, d)})'


def ic_abs(e, li, ls, d=2):
    """Forma corta para el resumen: 0.46, 95% CI 0.28 to 0.77."""
    return f'{num(e, d)}, 95% CI {num(li, d)} to {num(ls, d)}'


def ic_tab(e, li, ls, d=2):
    return f'{num(e, d)} ({num(li, d)} to {num(ls, d)})'


def resumen(series, d=1):
    """Media (DE) si todos los grupos pasan Shapiro-Wilk (p > 0.05); si no, mediana (P25–P75). Devuelve (etiqueta, celdas)."""
    normal = all(stats.shapiro(s.dropna()).pvalue > 0.05 for s in series if s.dropna().size >= 3 and s.dropna().nunique() > 1)
    if normal:
        d = max(d, 1)
        return 'mean (SD)', [f'{num(s.mean(), d)} ({num(s.std(ddof=1), d)})' for s in series]
    return 'median (P25–P75)', [f'{num(s.median(), d)} ({num(s.quantile(.25), d)}–{num(s.quantile(.75), d)})' for s in series]


def tabla(titulo, encabezado, filas, notas='', nombre=None, suplemento=False):
    sep = ['---'] + ['---'] * (len(encabezado) - 1)
    lineas = ['| ' + ' | '.join(encabezado) + ' |', '|' + '|'.join(sep) + '|']
    lineas += ['| ' + ' | '.join(str(c) for c in f) + ' |' for f in filas]
    # La Tabla 1 del artículo (diferencias con el plan) está escrita en el manuscrito, así que las de aquí empiezan en 2.
    numero = '{{TS_' + nombre + '}}' if suplemento else str(len(T_MAN) + 2)
    texto = f'Table: {"Supplementary " if suplemento else ""}Table {numero}. {titulo}\n\n' + '\n'.join(lineas)
    if notas:
        texto += '\n\n' + notas
    if suplemento:
        assert nombre in ORDEN_SUP, nombre
        T_SUP[nombre] = texto
        C[f'TABLA_S_{nombre}'] = texto
    else:
        T_MAN.append(texto)
        C[f'TABLA_{nombre or numero}'] = texto
        C[f'TN_{nombre or numero}'] = numero
    return numero


def leer(nombre, carpeta=RES):
    ruta = os.path.join(carpeta, nombre)
    return pd.read_csv(ruta) if os.path.exists(ruta) else None


def grupo(df):
    df = df.copy()
    df['grupo'] = df.group.map(NOMBRE)
    return df


# Datos -------------------------------------------------------------------------------------------------------
fot = leer('features_fotica_ica_regla.csv', DER)
if fot is None:
    sys.exit('Falta derivados/features_fotica_ica_regla.csv: correr antes 01_procesar_eeg.py fotica')
if 'excluido' in fot:
    fot = fot[fot.excluido.isna() | (fot.excluido == '')]
fot = grupo(fot)
minimo = leer('features_fotica_minimo.csv', DER)
rep = leer('features_reposo_reposo.csv', DER)
if rep is not None:
    rep = grupo(rep)
    rep_incl = rep[rep.excluido.isna() | (rep.excluido == '')] if 'excluido' in rep else rep
K = leer('cifras_clave.csv').set_index('clave').valor.to_dict()
desc = leer('descriptivos_indice.csv')
mm = leer('medias_marginales_log.csv')
clog = leer('contrastes_modelo_log.csv')
craw = leer('contrastes_modelo_especificado.csv')

# Muestra y exclusiones -----------------------------------------------------------------------------------------
if os.path.exists(PARTICIPANTES):
    part = pd.read_csv(PARTICIPANTES, sep='\t')
    C['N_PARTICIPANTES'] = str(len(part))
    for g, n in part.Group.map(NOMBRE).value_counts().items():
        C[f'N_PARTICIPANTES_{g}'] = str(n)
    fuera = sorted(set(part.participant_id) - set(fot.sub_id))
    motivos = []
    for s in fuera:
        fila = minimo[minimo.sub_id == s] if minimo is not None else pd.DataFrame()
        m = str(fila.excluido.iloc[0]) if len(fila) and 'excluido' in fila and pd.notna(fila.excluido.iloc[0]) else 'sin procesar'
        motivos.append((s, part.loc[part.participant_id == s, 'Group'].map(NOMBRE).iloc[0], m))
    C['N_EXCLUIDOS'] = str(len(fuera))
    C['EXCLUIDOS_DETALLE'] = '; '.join(f'{g}, {m}' for _, g, m in motivos) or 'none'
    print('Excluidos del análisis principal:', motivos or 'ninguno')
con_di = fot[[f'post_{f}Hz_di' for f in FRECS]].notna().any(axis=1)
C['N_TOTAL'] = str(int(con_di.sum()))
for g in GRUPOS:
    C[f'n_{g}'] = str(int((con_di & (fot.grupo == g)).sum()))
PALABRAS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}


def en_palabras(conteo):
    """{'AD': 1, 'FTD': 1} -> 'one AD and one FTD participant'."""
    partes = [f'{PALABRAS.get(n, n)} {g}' for g, n in conteo.items() if n]
    total = sum(conteo.values())
    return (' and '.join(partes) if len(partes) < 3 else ', '.join(partes[:-1]) + ' and ' + partes[-1]) + \
        (' participant' if total == 1 or len(partes) > 1 and all(n == 1 for n in conteo.values() if n) else ' participants')


if os.path.exists(PARTICIPANTES):
    C['EXCLUIDOS_TEXTO'] = en_palabras({g: sum(1 for _, gg, _ in motivos if gg == g) for g in GRUPOS}) if motivos else 'none'
sin = fot[~con_di]
C['N_SIN_DI'] = str(len(sin))
C['SIN_DI_TEXTO'] = (f"{PALABRAS.get(len(sin), len(sin))} {'/'.join(sorted(sin.grupo.unique()))} recording"
                     f"{'s' if len(sin) != 1 else ''}") if len(sin) else 'no recording'
if int(con_di.sum()) != int(K['n_total']):
    print('Aviso: hay sujetos sin índice en ninguna frecuencia; el modelo usa', int(con_di.sum()), 'de', int(K['n_total']))
C['N_PARCIALES'] = str(int(K['n_parciales'])) if 'n_parciales' in K else 'NA'
C['N_RETENCION'] = str(int(K['retencion_fallan'])) if 'retencion_fallan' in K else 'NA'
for f in FRECS:
    C[f'n_con_di_{f}'] = str(int(fot[f'post_{f}Hz_di'].notna().sum()))

# Tabla 1 -----------------------------------------------------------------------------------------------------
d = {g: fot[con_di & (fot.grupo == g)] for g in GRUPOS}
enc = ['Characteristic'] + [f'{g} (n = {len(d[g])})' for g in GRUPOS] + ['p']
filas = [['Women, n (%)'] + [f"{(d[g].sex == 'F').sum()} ({100 * (d[g].sex == 'F').mean():.0f})" for g in GRUPOS]
         + [pv(stats.chi2_contingency(pd.crosstab(pd.concat(d.values()).grupo, pd.concat(d.values()).sex))[1])]]
for var, etiqueta, dec in (('age', 'Age, years', 1), ('mmse', 'MMSE', 0), ('dur_s', 'Photic recording, min', 1),
                           ('n_bad_ch', 'Interpolated channels, n', 0), ('n_ica_excl', 'ICA components removed, n', 0)):
    s = [(d[g][var] / (60 if var == 'dur_s' else 1)) for g in GRUPOS]
    est, celdas = resumen(s, dec)
    if var == 'mmse':
        p = stats.mannwhitneyu(d['AD'].mmse, d['FTD'].mmse).pvalue
        C['p_mmse_AD_FTD'] = p_txt(p)
        celda_p = f'{pv(p)}ᵃ'
        est = 'median (P25–P75)'
        celdas = [f"{num(x.median(), 0)} ({num(x.quantile(.25), 0)}–{num(x.quantile(.75), 0)})" for x in s]
    else:
        celda_p = pv(stats.kruskal(*[x.dropna() for x in s]).pvalue)
    filas.append([f'{etiqueta}, {est}'] + celdas + [celda_p])
    C[f'T1_{var}'] = '; '.join(f'{g} {c}' for g, c in zip(GRUPOS, celdas))
filas.append(['Participants with a DI at 5/10/15/20 Hz, n'] +
             ['/'.join(str(int(d[g][f'post_{f}Hz_di'].notna().sum())) for f in FRECS) for g in GRUPOS] + [''])
est, celdas = resumen([d[g].post_10Hz_nep.dropna() for g in GRUPOS], 0)
filas.append([f'Clean epochs at 10 Hz, {est}'] + celdas + [pv(stats.kruskal(*[d[g].post_10Hz_nep.dropna() for g in GRUPOS]).pvalue)])
C['epocas10'] = '; '.join(f'{g} {c}' for g, c in zip(GRUPOS, celdas))
if rep is not None:
    dr = {g: rep_incl[rep_incl.grupo == g] for g in GRUPOS}
    est, celdas = resumen([dr[g].dur_s / 60 for g in GRUPOS], 1)
    filas.append([f'Resting recording, min, {est}'] + celdas + [pv(stats.kruskal(*[dr[g].dur_s for g in GRUPOS]).pvalue)])
    filas.append(['Resting recordings analyzed, n'] + [str(len(dr[g])) for g in GRUPOS] + [''])
notas = ('Chi-square test for sex and Kruskal–Wallis tests for the other characteristics. Mean (SD) is shown when the '
         'Shapiro–Wilk test did not reject normality in any group; otherwise median (P25–P75). DI, driving index; ICA, '
         'independent component analysis; MMSE, Mini-Mental State Examination. ᵃ AD vs FTD, Mann–Whitney test.')
tabla('Characteristics of the participants included in the analysis of the photic recordings.', enc, filas, notas, 'participantes')

# Tabla 2 -----------------------------------------------------------------------------------------------------
filas = [['Participants with data, n (CN/AD/FTD)'] +
         ['/'.join(str(int(desc[(desc.freq_f == f) & (desc.group_label == g)].n.iloc[0])) for g in GRUPOS) for f in FRECS]]
filas.append(['Median (P25–P75)', '', '', '', ''])
for g in GRUPOS:
    fila = [f' {g}']
    for f in FRECS:
        x = desc[(desc.freq_f == f) & (desc.group_label == g)].iloc[0]
        fila.append(f'{num(x.mediana)} ({num(x.p25)}–{num(x.p75)})')
        C[f'med_{g}_{f}'] = f'{num(x.mediana)} (P25–P75 {num(x.p25)} to {num(x.p75)})'
    filas.append(fila)
filas.append(['Geometric mean (95% CI), mixed model', '', '', '', ''])
for g in GRUPOS:
    fila = [f' {g}']
    for f in FRECS:
        x = mm[(mm.freq_f == f) & (mm.group_label == g)].iloc[0]
        fila.append(ic_tab(x.media_geom, x.li, x.ls))
        C[f'gm_{g}_{f}'] = ic_txt(x.media_geom, x.li, x.ls)
    filas.append(fila)
filas.append(['Ratio of geometric means (95% CI)', '', '', '', ''])
for a, b in PARES:
    fila, fila_p = [f' {a}/{b}'], ['  Adjusted p']
    for f in FRECS:
        x = clog[(clog.contraste == f'{a} / {b}') & (clog.freq == f)].iloc[0]
        fila.append(ic_tab(x.estimacion, x.li, x.ls))
        fila_p.append(pv(x.p_BH))
        C[f'r_{a}_{b}_{f}'] = f'{ic_txt(x.estimacion, x.li, x.ls)}, {p_txt(x.p_BH, True)}'
        C[f'r_{a}_{b}_{f}_p'] = p_txt(x.p, False)
        C[f'r_{a}_{b}_{f}_abs'] = ic_abs(x.estimacion, x.li, x.ls)
    filas += [fila, fila_p]
otras = clog[(clog.freq != 10) & clog.contraste.isin([f'{a} / {b}' for a, b in PARES])]
C['P_MIN_OTRAS'] = pv(otras.p_BH.min())
C['F_log_inter'] = (f"F({int(K['Flog_interaccion_df1'])}, {num(K['Flog_interaccion_df2'], 1)}) = "
                    f"{num(K['Flog_interaccion'])}, {p_txt(K['Flog_interaccion_p'])}")
C['F_raw_inter'] = (f"F({int(K['F_interaccion_df1'])}, {num(K['F_interaccion_df2'], 1)}) = "
                    f"{num(K['F_interaccion'])}, {p_txt(K['F_interaccion_p'])}")
C['F_log_grupo'] = f"F({int(K['Flog_grupo_df1'])}, {num(K['Flog_grupo_df2'], 1)}) = {num(K['Flog_grupo'])}, {p_txt(K['Flog_grupo_p'])}"
C['F_log_frec'] = (f"F({int(K['Flog_frecuencia_df1'])}, {num(K['Flog_frecuencia_df2'], 1)}) = {num(K['Flog_frecuencia'])}, "
                   f"{p_txt(K['Flog_frecuencia_p'])}")
notas = ('Geometric means and their ratios come from the linear mixed model of the log DI with group, stimulation frequency '
         'and their interaction, age, sex and the number of clean epochs as fixed effects and a random intercept per '
         f'participant. Group × frequency interaction, {C["F_log_inter"]}. p values were adjusted with the '
         'Benjamini–Hochberg procedure across the four frequencies. The planned model on the raw scale is reported in '
         'Supplementary Table {{TS_escala_original}}. DI, driving index.')
tabla('Photic driving index by group and stimulation frequency.', ['', '5 Hz', '10 Hz', '15 Hz', '20 Hz'], filas, notas, 'indice')

# Tabla 3 -----------------------------------------------------------------------------------------------------
MODELOS = {'LogReg_ElasticNet': 'Elastic-net logistic regressionᵃ', 'SVM_RBF': 'SVM-RBF', 'RandomForest': 'Random forest',
           'GradBoost': 'Gradient boosting', 'XGBoost': 'XGBoost'}
CONJ = {'rest_only': 'Resting', 'photic_only': 'Photic', 'combined': 'Combined'}
cl = leer('clasificacion_loso.csv')
if cl is not None:
    cl['pca_90'] = cl.pca_90.astype(str).str.lower().eq('true')
    tc = leer('tabla_caracteristicas.csv')
    n_feat = {'rest_only': int(tc.feature.str.startswith('rest').sum()), 'photic_only': int(tc.feature.str.startswith('photic').sum())}
    n_feat['combined'] = n_feat['rest_only'] + n_feat['photic_only']
    filas = []
    for fs, etq in CONJ.items():
        for m, nm in MODELOS.items():
            x = cl[(cl.features == fs) & (cl.model == m) & ~cl.pca_90].iloc[0]
            filas.append([f'{etq} ({n_feat[fs]})' if m == 'LogReg_ElasticNet' else '', nm.replace('ᵃ', '') if fs != 'rest_only' else nm,
                          ic_tab(x.bal_acc, x.bal_acc_li, x.bal_acc_ls, 3), ic_tab(x.macro_f1, x.macro_f1_li, x.macro_f1_ls, 3),
                          ic_tab(x.auc, x.auc_li, x.auc_ls, 3)])
            C[f'cl_{fs}_{m}'] = (f'balanced accuracy {ic_txt(x.bal_acc, x.bal_acc_li, x.bal_acc_ls, 3)}, AUC '
                                 f'{ic_txt(x.auc, x.auc_li, x.auc_ls, 3)}')
            C[f'bal_{fs}_{m}'] = ic_txt(x.bal_acc, x.bal_acc_li, x.bal_acc_ls, 3)
    C['N_CLASIF'] = str(int(cl.n.iloc[0]))
    for fs in CONJ:
        x = cl[(cl.features == fs) & ~cl.pca_90]
        C[f'BAL_RANGO_{fs}'] = f'{num(x.bal_acc.min(), 3)} to {num(x.bal_acc.max(), 3)}'
    pm, h5, mc = leer('clasificacion_permutacion.csv'), leer('clasificacion_H5_permutacion_pareada.csv'), leer('clasificacion_mcnemar.csv')
    nota_extra = []
    if pm is not None:
        if 'features' not in pm:
            pm['features'] = 'combined'
        for _, r in pm.iterrows():
            C[f'perm_{r.features}_{r.model}'] = f'p = {pv(r.p)}' if pv(r.p)[0] != '<' else f'p {pv(r.p)}'
            C[f'perm_nulo_{r.features}_{r.model}'] = f'{num(r.nulo_media, 3)} (SD {num(r.nulo_de, 3)})'
        partes = []
        if 'perm_photic_only_LogReg_ElasticNet' in C:
            partes.append(f"elastic net with photic features (H4), {C['perm_photic_only_LogReg_ElasticNet']}")
        partes += [f"{nm} with combined features, {C['perm_combined_' + m]}" for m, nm in
                   (('LogReg_ElasticNet', 'elastic net'), ('SVM_RBF', 'SVM-RBF')) if 'perm_combined_' + m in C]
        nota_extra.append(f'Label permutation against chance ({int(pm.n_perm.iloc[0])} permutations): ' + '; '.join(partes) + '.')
    if h5 is not None:
        for _, r in h5.iterrows():
            C[f'h5_{r.model}'] = f'Δ = {num(r.delta, 3)}, one-sided p = {pv(r.p_unilateral)}'.replace('= <', '<')
        nota_extra.append('Gain of the combined over the resting set (H5, paired permutation, {} permutations): elastic net '
                          '{}; SVM-RBF {}.'.format(int(h5.n_perm.iloc[0]), C['h5_LogReg_ElasticNet'], C['h5_SVM_RBF']))
    if mc is not None:
        for _, r in mc.iterrows():
            C[f'mcnemar_{r.model}'] = (f'{int(r.solo_combinado)} participants classified correctly only with the combined set '
                                       f'and {int(r.solo_reposo)} only with the resting set, exact p = {pv(r.p_exacta)}').replace('= <', '<')
    notas = (f'Leave-one-subject-out cross-validation, n = {C["N_CLASIF"]}. 95% confidence intervals from bootstrap resamples '
             'of participants. Chance balanced accuracy is 0.333. Number of features in parentheses. ' + ' '.join(nota_extra) +
             ' ᵃ Model named in the analysis plan. AUC, macro-averaged one-vs-rest area under the receiver operating characteristic curve; SVM-RBF, '
             'support vector machine with a radial basis function kernel.')
    tabla('Three-class classification (AD, FTD, CN) by feature set and model.',
          ['Features', 'Model', 'Balanced accuracy (95% CI)', 'Macro-F1 (95% CI)', 'AUC (95% CI)'], filas, notas, 'clasificacion')

# Suplemento ----------------------------------------------------------------------------------------------------
# S1. Versiones de los programas
filas = [['Python', sys.version.split()[0]]]
for p in ('mne', 'numpy', 'scipy', 'pandas', 'scikit-learn', 'xgboost', 'matplotlib'):
    try:
        filas.append([p, metadata.version(p)])
    except metadata.PackageNotFoundError:
        pass
PAQ_R = ['lme4', 'lmerTest', 'emmeans', 'nlme', 'glmmTMB', 'clubSandwich', 'quantreg', 'DHARMa', 'effectsize', 'car',
         'sandwich', 'lmtest', 'dplyr', 'tidyr']
try:
    out = subprocess.run(['Rscript', '-e', 'cat(paste(R.version$major, R.version$minor, sep = "."), "\\n"); for (p in c(' +
                          ', '.join(f'"{p}"' for p in PAQ_R) + ')) cat(p, as.character(packageVersion(p)), "\\n")'],
                         capture_output=True, text=True, timeout=120).stdout.split('\n')
    filas.append(['R', out[0].strip()])
    filas += [l.split() for l in out[1:] if l.strip()]
except (OSError, subprocess.SubprocessError):
    filas.append(['R', 'no disponible al correr este script'])
tabla('Software and versions.', ['Software', 'Version'], filas, 'All analyses ran on macOS with a fixed random seed.', 'versiones', True)

# S2. Características de la clasificación
if cl is not None:
    tabla('Features used for classification.', ['Feature', 'Condition', 'Region', 'Measure'],
          tc[['feature', 'condition', 'region', 'measure']].values.tolist(),
          'Spectral features were computed from the mean power spectral density of the clean 2-s epochs of each region.',
          'caracteristicas', True)

# S3. Datos por frecuencia
ep = leer('tablaS1_epocas.csv')
ojos = leer('marcadores_ojos_por_sujeto.csv')
filas = []
for f in FRECS:
    for g in GRUPOS:
        x = ep[(ep.name == f'post_{f}Hz_nep') & (ep.group_label == g)].iloc[0]
        fila = [f'{f} Hz' if g == 'CN' else '', g, int(x.con_datos), f'{num(x.mediana, 0)} ({num(x.p25, 0)}–{num(x.p75, 0)})',
                f'{num(x.minimo, 0)}–{num(x.maximo, 0)}', int(x.con_2_o_mas)]
        if ojos is not None:
            o = ojos.merge(fot[['sub_id', 'grupo']], left_on='sub', right_on='sub_id')
            v = o.loc[o.grupo == g, f'ec_s_{f}Hz']
            fila.append(f'{num(v.median(), 1)} ({num(v.quantile(.25), 1)}–{num(v.quantile(.75), 1)})')
        filas.append(fila)
enc = ['Frequency', 'Group', 'Participants with data', 'Clean epochs, median (P25–P75)', 'Range', 'With ≥ 2 epochs']
if ojos is not None:
    enc.append('Eyes-closed time before rejection, s, median (P25–P75)')
tabla('Clean posterior eyes-closed epochs (2 s) by stimulation frequency and group.', enc, filas,
      'Epochs were rejected when the peak-to-peak amplitude in a posterior channel reached 150 µV.', 'epocas', True)

# S4. Supuestos
sup = leer('supuestos.csv')
NOM_SUP = {'LMM escala original': 'Residuals, raw scale', 'LMM escala log': 'Residuals, log scale',
           'interceptos aleatorios, original': 'Participant intercepts, raw scale',
           'interceptos aleatorios, log': 'Participant intercepts, log scale'}
filas = [[NOM_SUP.get(r.modelo, r.modelo), num(r.shapiro_W, 3), pv(r.shapiro_p), num(r.asimetria), num(r.curtosis_exceso),
          pv(r.levene_p), pv(r.fligner_p), f'{num(r.de_CN)}/{num(r.de_AD)}/{num(r.de_FTD)}'] for r in sup.itertuples()]
o = sup[sup.modelo == 'LMM escala original'].iloc[0]
l = sup[sup.modelo == 'LMM escala log'].iloc[0]
C['S_SUPUESTOS'] = (f'Shapiro–Wilk p {pv(o.shapiro_p)}' if pv(o.shapiro_p)[0] == '<' else f'Shapiro–Wilk p = {pv(o.shapiro_p)}')
C['S_SUPUESTOS'] += (f', skewness {num(o.asimetria)}; likelihood-ratio test of group-specific variances '
                     + p_txt(K['varident_original_p']))
C['sup_log'] = (f'Shapiro–Wilk p = {pv(l.shapiro_p)}, skewness {num(l.asimetria)}; group-specific variances '
                + p_txt(K['varident_log_p'])).replace('= <', '<')
C['S_SUPUESTOS'] = C['S_SUPUESTOS'].replace('= <', '<')
notas = ('Likelihood-ratio test of group-specific residual variances (nlme): raw scale, χ² = {}, {}; log scale, χ² = {}, {}. '
         'Skewness and excess kurtosis are moment estimates.').format(
    num(K['varident_original_L']), p_txt(K['varident_original_p']), num(K['varident_log_L']), p_txt(K['varident_log_p']))
tabla('Distribution of the residuals and participant intercepts of the mixed model on the raw and log scales.',
      ['', 'Shapiro–Wilk W', 'p', 'Skewness', 'Excess kurtosis', 'Levene p', 'Fligner–Killeen p', 'SD, CN/AD/FTD'],
      filas, notas, 'supuestos', True)

# S5. Modelo planeado en escala original
filas = []
for a, b in PARES:
    for f in FRECS:
        x = craw[(craw.contraste == f'{a} - {b}') & (craw.freq == f)].iloc[0]
        filas.append([f'{a} − {b}' if f == 5 else '', f'{f} Hz', ic_tab(x.estimacion, x.li, x.ls), pv(x.p), pv(x.p_BH)])
        C[f'd_{a}_{b}_{f}'] = f'{ic_txt(x.estimacion, x.li, x.ls)}, {p_txt(x.p_BH, True)}'
tabla('Group differences in the driving index with the planned model on the raw scale.',
      ['Contrast', 'Frequency', 'Difference (95% CI)', 'p', 'Adjusted p'], filas,
      f'Group × frequency interaction, {C["F_raw_inter"]}. Adjustment with the Benjamini–Hochberg procedure across the four frequencies.',
      'escala_original', True)

# S6. g de Hedges
gh = leer('H2_hedges_g.csv')
filas = []
for r in gh.itertuples():
    filas.append([r.contraste.replace(' - ', ' − '), 'Raw' if r.escala == 'original' else 'Log', f'{r.n_a}/{r.n_b}', ic_tab(r.g, r.li, r.ls)])
    C[f'g_{r.contraste.replace(" - ", "_")}_{r.escala}'] = ic_txt(r.g, r.li, r.ls)
tabla("Standardized group differences in the driving index at 10 Hz (Hedges' g).", ['Contrast', 'Scale', 'n', 'g (95% CI)'], filas,
      'The analysis plan stated H2 as a difference between AD and CN of at least 0.5 standard deviations.', 'hedges', True)

# S7. Estimadores alternativos a 10 Hz
alt = leer('estimadores_alternativos_10Hz.csv')
NOM_ALT = [('LMM, escala original', 'Mixed model, raw scale (planned)', 'diff'),
           ('LMM original con varianza por grupo', 'Mixed model, raw scale, group-specific variances', 'diff'),
           ('LMM original con EE robustos', 'Mixed model, raw scale, CR2 cluster-robust SE', 'diff'),
           ('LMM escala log (razón', 'Mixed model, log scale (primary)', 'ratio'),
           ('LMM escala log con varianza', 'Mixed model, log scale, group-specific variances', 'ratio'),
           ('GLMM gamma', 'Gamma mixed model, log link, group-specific dispersion', 'ratio'),
           ('Regresión de la mediana', 'Median regression, bootstrap SE', 'diff'),
           ('Permutación de Freedman-Lane, OLS a 10 Hz, escala original', 'Freedman–Lane permutation, raw scale', 'diff'),
           ('Permutación de Freedman-Lane, OLS a 10 Hz, escala log', 'Freedman–Lane permutation, log scale', 'logdiff'),
           ('Rangos', 'Mann–Whitney with Hodges–Lehmann difference, Bonferroni ×3', 'diff')]
filas = []
for clave, etq, tipo in NOM_ALT:
    sub = alt[alt.modelo.str.startswith(clave)]
    if not len(sub):
        continue
    fila = [etq, {'diff': 'Difference', 'ratio': 'Ratio', 'logdiff': 'Log difference'}[tipo]]
    for a, b in PARES:
        x = sub[sub.contraste.isin([f'{a} - {b}', f'{a} / {b}'])]
        if not len(x):
            fila.append('')
        elif pd.isna(x.estimacion.iloc[0]):
            fila.append(f'p = {pv(x.p.iloc[0])}'.replace('= <', '<'))
        else:
            fila.append(f'{ic_tab(x.estimacion.iloc[0], x.li.iloc[0], x.ls.iloc[0])}; {pv(x.p.iloc[0])}')
    filas.append(fila)
C['kw10'] = f"H = {num(K['kw10_H'])}, {p_txt(K['kw10_p'])}"
tabla('Group contrasts at 10 Hz with alternative estimators.', ['Estimator', 'Effect', 'AD vs CN', 'FTD vs CN', 'AD vs FTD'],
      filas, 'Each cell shows the estimate (95% CI); p, unadjusted except for the Bonferroni correction of the Mann–Whitney tests. '
      'Freedman–Lane tests give p values only. Kruskal–Wallis test across the three groups, ' + C['kw10'] + '.',
      'alternativos', True)

# S8 y S9. Sensibilidades a 10 Hz
sen = leer('sensibilidades_10Hz.csv')
NOM_SEN = [('(0) Principal', 'Primary analysis'), ('(i) ', 'AD younger than 55 years excluded'),
           ('(ii) ', 'FTD younger than 55 years excluded'), ('(xi) ', 'FTD younger than 50 years excluded (plan)'),
           ('(iii) ', 'AD with MMSE below 10 excluded'), ('(iv) ', 'Men only'), ('(v) ', 'Women only'),
           ('(vi) ', 'Three or fewer interpolated channels'), ('(vii) ', 'Ten or fewer ICA components removed'),
           ('(viii) pipeline minimo, mismos', 'No ICA, same participants'), ('(viii) pipeline minimo, todos', 'No ICA, all participants with data'),
           ('(viii) pipeline ica_sin_regla, mismos', 'ICA without the protective rule, same participants'),
           ('(viii) pipeline ica_sin_regla, todos', 'ICA without the protective rule, all participants with data'),
           ('(ix) ', 'Number of epochs not adjusted for'), ('(ix b) ', "Participant's total clean epochs as covariate"),
           ('(xii) ', 'Participants with a DI at all four frequencies (plan)'), ('(xiii) ', 'Retention rule of the plan'),
           ('(xiv) protocolo, variante epoca_1s', '1-s epochs (plan)'), ('(xiv) protocolo, variante epoca_4s', '4-s epochs (plan)'),
           ('(xiv) protocolo, variante ref_promedio', 'Common average reference (plan)'),
           ('(xiv) protocolo, variante umbral_200', '200 µV rejection threshold (plan)'),
           ('(xiv) protocolo, variante ojos_ambos', 'Eyes open and closed (plan)'),
           ('(xiv) protocolo, variante rechazo_protocolo', 'Rejection criteria of the plan'),
           ('(xv) derivados de los autores, mismos', "Authors' preprocessed derivatives (plan), same participants"),
           ('(xv) derivados de los autores, todos', "Authors' preprocessed derivatives (plan), all participants with data")]
for escala, sufijo, titulo, nombre in (('log', '[log(di)]', 'log scale (ratios of geometric means)', 'sens_log'),
                                       ('raw', '[di]', 'raw scale (differences)', 'sens_raw')):
    filas = []
    for clave, etq in NOM_SEN:
        sub = sen[sen.modelo.str.startswith(clave) & sen.modelo.str.endswith(sufijo)]
        if not len(sub):
            continue
        fila = [etq, int(sub.n_sujetos.iloc[0])]
        for a, b in PARES:
            x = sub[sub.contraste.isin([f'{a} - {b}', f'{a} / {b}'])].iloc[0]
            fila.append(f'{ic_tab(x.estimacion, x.li, x.ls)}; {pv(x.p_BH)}')
        filas.append(fila)
    if escala == 'raw':
        for clave, etq in (('[di_log1p]', 'log(1 + DI)'), ('[di_win]', 'DI winsorized at 5% and 95%')):
            sub = sen[sen.modelo.str.endswith(clave)]
            if len(sub):
                filas.append([etq, int(sub.n_sujetos.iloc[0])] + [
                    f'{ic_tab(x.estimacion, x.li, x.ls)}; {pv(x.p_BH)}' for x in
                    (sub[sub.contraste == f'{a} - {b}'].iloc[0] for a, b in PARES)])
    # Sin ICA y sin la regla protectora, «mismos sujetos» y «todos» coinciden cuando ningún sujeto se pierde en un solo
    # pipeline: entonces se muestra una fila.
    for base in ('No ICA', 'ICA without the protective rule', "Authors' preprocessed derivatives (plan)"):
        i1 = next((i for i, x in enumerate(filas) if x[0] == f'{base}, same participants'), None)
        i2 = next((i for i, x in enumerate(filas) if x[0] == f'{base}, all participants with data'), None)
        if i1 is not None and i2 is not None and filas[i1][1:] == filas[i2][1:]:
            filas[i1][0] = base
            del filas[i2]
    tabla(f'Sensitivity analyses of the group contrasts at 10 Hz, {titulo}.', ['Analysis', 'n', 'AD vs CN', 'FTD vs CN', 'AD vs FTD'],
          filas, 'Each cell shows the estimate (95% CI); p adjusted across the four frequencies. (plan), named in the analysis plan.',
          nombre, True)
for clave_s, nombre_s in (('(viii) pipeline minimo, mismos', 'sinica'), ('(viii) pipeline ica_sin_regla, mismos', 'sinregla'),
                          ('(xiii) ', 'retencion'), ('(xiv) protocolo, variante rechazo_protocolo', 'rechazo'),
                          ('(xv) derivados de los autores, mismos', 'derivados'), ('(xv) derivados de los autores, todos', 'derivados_todos')):
    for a, b in PARES:
        x = sen[sen.modelo.str.startswith(clave_s) & sen.modelo.str.endswith('[log(di)]') & (sen.contraste == f'{a} / {b}')]
        if len(x):
            x = x.iloc[0]
            C[f'sens_{nombre_s}_{a}_{b}'] = f'{ic_txt(x.estimacion, x.li, x.ls)}, {p_txt(x.p_BH, True)}'
            C[f'sens_{nombre_s}_{a}_{b}_abs'] = ic_abs(x.estimacion, x.li, x.ls)
# Resumen para el texto: sensibilidades en escala log sin el análisis principal, sin los subgrupos por sexo (van en el
# análisis exploratorio de sexo) y sin filas repetidas.
# Los derivados de los autores van aparte en el texto, con su propia frase.
if 'deriv_quitado_pct_med' in K:
    C['DERIV_QUITADO'] = (f"{num(float(K['deriv_quitado_pct_med']), 1)}% (P25–P75 {num(float(K['deriv_quitado_pct_p25']), 1)}% "
                          f"to {num(float(K['deriv_quitado_pct_p75']), 1)}%)")
# Control del mapeo de marcas en los derivados (01_procesar_eeg.py derivados, 11-12-2026): marcas que conserva cada
# derivado y que tienen etiqueta en el events.tsv crudo, registros comparados y desfase máximo frente a la marca llevada.
_fd = os.path.join(DER, 'features_derivados_autores.csv')
if os.path.exists(_fd):
    _d = pd.read_csv(_fd)
    _ok = _d[_d.desfase_max_s.notna()]
    C['DERIV_MARCAS'] = f"{int(_ok.n_marcas_derivado.sum()):,} markers in {len(_ok)} recordings"
    C['DERIV_DESFASE'] = f"{num(float(_ok.desfase_max_s.max()), 3)} s"
s10 = sen[sen.modelo.str.endswith('[log(di)]') & ~sen.modelo.str.startswith(('(0)', '(iv) ', '(v) ', '(xv) '))]
for par in ('AD / CN', 'FTD / CN'):
    x = s10[s10.contraste == par].drop_duplicates(['estimacion', 'li', 'ls', 'n_sujetos'])
    k = par.replace(' / ', '_')
    C[f'SENS_RANGO_{k}'] = f'{num(x.estimacion.min())} to {num(x.estimacion.max())}'
    C[f'SENS_SIG_{k}'] = str(int((x.ls < 1).sum()))
    C['SENS_N'] = str(len(x))

# S10. Amplitud (H1)
h1 = leer('H1_efecto_de_grupo_por_frecuencia.csv')
if h1 is not None:
    NOM_VAR = {'principal': 'Primary pipeline', 'minimo': 'No ICA', 'ica_sin_regla': 'ICA without the protective rule',
               'epoca_1s': '1-s epochs', 'epoca_4s': '4-s epochs', 'ref_promedio': 'Common average reference',
               'umbral_200': '200 µV threshold', 'ojos_ambos': 'Eyes open and closed', 'rechazo_protocolo': 'Rejection criteria of the plan'}
    filas = []
    for (var, y), sub in h1.groupby(['variante', 'y'], sort=False):
        fila = [NOM_VAR.get(var, var), 'log amplitude' if y.startswith('log') else 'amplitude']
        for f in FRECS:
            x = sub[sub.freq == f]
            fila.append(f'{num(x.F.iloc[0])}; {pv(x.p_BH.iloc[0])}' if len(x) else '')
            if var == 'principal' and y.startswith('log') and len(x):
                C[f'H1_{f}'] = f'F({int(x.df1.iloc[0])}, {num(x.df2.iloc[0], 1)}) = {num(x.F.iloc[0])}, {p_txt(x.p_BH.iloc[0], True)}'
        filas.append(fila)
    h1c = leer('H1_contrastes.csv')
    if h1c is not None:
        for _, x in h1c[h1c.modelo == 'H1, LMM log(amp)'].iterrows():
            a, b = [t.strip() for t in x.contraste.split('/')]
            C[f'h1_{a}_{b}_{int(x.freq)}'] = f'{ic_txt(x.estimacion, x.li, x.ls)}, {p_txt(x.p_BH, True)}'
    tabla('Group effect on the amplitude at the stimulation frequency (H1).', ['Pipeline', 'Outcome', '5 Hz', '10 Hz', '15 Hz', '20 Hz'],
          filas, 'Each cell shows the F statistic of the group effect; p adjusted across the four frequencies.', 'H1', True)

# Picos del espectro posterior sin estímulo (Figura 3): frecuencia del pico del espectro medio de cada grupo entre 7 y 13 Hz
# y mediana (P25–P75) del pico de cada participante, con las mismas épocas que la figura.
rz = os.path.join(DER, 'epocas_post_fotica.npz')
if os.path.exists(rz):
    z = np.load(rz)
    fr = z['freqs']
    w = (fr >= 7) & (fr <= 13)
    for g in GRUPOS:
        esp, picos = [], []
        for s_ in fot.loc[(fot.grupo == g) & con_di, 'sub_id']:
            k = f'ica_regla/{s_}/nostim'
            if k in z.files:
                e = z[k].astype(float).mean(axis=0)
                esp.append(np.log10(e[w] * 1e12))
                picos.append(fr[w][np.argmax(e[w])])
        if esp:
            C[f'pico_nostim_{g}'] = num(fr[w][np.argmax(np.mean(esp, axis=0))], 1)
            C[f'pico_ind_nostim_{g}'] = (f'{num(np.median(picos), 1)} Hz (P25–P75 {num(np.percentile(picos, 25), 1)}–'
                                         f'{num(np.percentile(picos, 75), 1)})')

# S11. Control del alfa sin estímulo
b1 = leer('B1_modelos.csv')
if b1 is not None:
    NOM_CTRL = {'sin_estimulo': 'Periods without stimulation, same recording', 'reposo_ds004504': 'Resting recording, ds004504'}
    filas = []
    for ctrl in b1.control.unique():
        x = b1[(b1.control == ctrl) & (b1.escala == 'log(di)')]
        for a in ('AD', 'FTD'):
            dentro = {c: x[(x.tipo == 'dentro de condición') & (x.contrast == f'{a} / CN') & (x.condicion == c)].iloc[0]
                      for c in ('control', 'fotica')}
            it = x[(x.tipo == 'interacción') & (x['group_label_trt.vs.ctrl'] == f'{a} / CN')].iloc[0]
            kc = f'B1_{ctrl}_ancova_{a}'
            anc = (f"{ic_tab(float(K[kc]), float(K[kc + '_li']), float(K[kc + '_ls']))}; {pv(float(K[kc + '_p']))}"
                   if kc in K else '')
            if kc in K:
                C[f'B1_{ctrl}_{a}_ancova'] = (f"{ic_txt(float(K[kc]), float(K[kc + '_li']), float(K[kc + '_ls']))}, "
                                             f"{p_txt(float(K[kc + '_p']))}")
            etiqueta = NOM_CTRL.get(ctrl, ctrl) + (f" (n = {int(float(K[f'B1_{ctrl}_n']))} with both measures)"
                                                  if f'B1_{ctrl}_n' in K else '')
            filas.append([etiqueta if a == 'AD' else '', f'{a}/CN',
                          ic_tab(dentro['control'].ratio, dentro['control']['lower.CL'], dentro['control']['upper.CL']),
                          ic_tab(dentro['fotica'].ratio, dentro['fotica']['lower.CL'], dentro['fotica']['upper.CL']),
                          ic_tab(it.ratio, it['lower.CL'], it['upper.CL']), pv(it['p.value']), anc])
            C[f'B1_{ctrl}_{a}_inter'] = f"{ic_txt(it.ratio, it['lower.CL'], it['upper.CL'])}, {p_txt(it['p.value'])}"
            C[f'B1_{ctrl}_{a}_inter_abs'] = ic_abs(it.ratio, it['lower.CL'], it['upper.CL'])
            C[f'B1_{ctrl}_{a}_control_abs'] = ic_abs(dentro['control'].ratio, dentro['control']['lower.CL'], dentro['control']['upper.CL'])
            C[f'B1_{ctrl}_{a}_control'] = ic_txt(dentro['control'].ratio, dentro['control']['lower.CL'], dentro['control']['upper.CL'])
            C[f'B1_{ctrl}_{a}_fotica'] = ic_txt(dentro['fotica'].ratio, dentro['fotica']['lower.CL'], dentro['fotica']['upper.CL'])
        if f'B1_{ctrl}_rho' in K:
            C[f'B1_{ctrl}_rho'] = (f"Spearman ρ = {num(float(K[f'B1_{ctrl}_rho']))}, {p_txt(float(K[f'B1_{ctrl}_rho_p']))}, "
                                   f"n = {int(float(K[f'B1_{ctrl}_n']))}")
            C[f'B1_{ctrl}_n'] = str(int(float(K[f'B1_{ctrl}_n'])))
    tabla('Driving index at 10 Hz during stimulation and in the control condition (endogenous alpha activity).',
          ['Control condition', 'Contrast', 'Ratio in the control condition', 'Ratio during stimulation',
           'Group × condition ratio (95% CI)', 'p', 'Ratio during stimulation adjusted for the control index; p'], filas,
          'Mixed models of the log DI with condition, group and their interaction, age and sex, and a random intercept per participant. '
          'The group × condition ratio is the ratio during stimulation divided by the ratio in the control condition. The last column '
          'comes from a linear model of the log DI during stimulation with group, the log control index, age, sex and the number of '
          'clean epochs (HC3 standard errors).', 'B1', True)
    ns = leer('B1_indice_sin_estimulo.csv')
    if ns is not None:
        x = ns[ns.freq == 'post_nostim_di_10Hz']
        C['nostim_segundos'] = num(x.segundos_mediana.median(), 0)
    rr = leer('features_reposo_reposo.csv', DER)
    if rr is not None and 'rest_post_nep' in rr:
        rr = rr[rr.excluido.isna() | (rr.excluido == '')] if 'excluido' in rr else rr
        v = rr.rest_post_nep.dropna()
        C['nep_reposo'] = f'{num(v.median(), 0)} (P25–P75 {num(v.quantile(.25), 0)}–{num(v.quantile(.75), 0)})'
        C['N_REPOSO'] = str(len(rr))
        fuera_r = rr0 = leer('features_reposo_reposo.csv', DER)
        fuera_r = rr0[rr0.excluido.notna() & (rr0.excluido != '')] if 'excluido' in rr0 else rr0.iloc[0:0]
        C['N_EXCL_REPOSO'] = str(len(fuera_r))
        C['EXCL_REPOSO_TEXTO'] = (en_palabras({g: int((fuera_r.group.map({'A': 'AD', 'C': 'CN', 'F': 'FTD'}) == g).sum())
                                               for g in GRUPOS}) if len(fuera_r) else 'none')

# S12. TAR e IAF
ti = leer('tar_iaf.csv')
if ti is not None:
    NOM_TI = {'TAR fótica 10 Hz, OLS': 'TAR during 10-Hz stimulation', 'log TAR fótica 10 Hz, OLS': 'TAR during 10-Hz stimulation, ratio to CN (log model)',
              'TAR fótica 10 Hz, OLS con épocas': 'TAR during 10-Hz stimulation, adjusted for epochs', 'TAR reposo, OLS': 'Resting TAR',
              'log TAR reposo, OLS': 'Resting TAR, ratio to CN (log model)', 'IAF reposo, OLS': 'Resting IAF, Hz'}
    CLAVE_TI = {'TAR fótica 10 Hz, OLS': 'tar10', 'log TAR fótica 10 Hz, OLS': 'logtar10', 'TAR fótica 10 Hz, OLS con épocas': 'tar10_epocas',
                'TAR reposo, OLS': 'tar_reposo', 'log TAR reposo, OLS': 'logtar_reposo', 'IAF reposo, OLS': 'iaf_reposo'}
    filas = []
    for mod, sub in ti.groupby('modelo', sort=False):
        fila = [NOM_TI.get(mod, mod), int(sub.n.iloc[0])]
        for t in ('group_labelAD', 'group_labelFTD'):
            x = sub[sub.termino == t].iloc[0]
            e, li, ls = x.estimacion, x.li, x.ls
            if mod.startswith('log '):   # el modelo log se presenta como razón frente a CN
                e, li, ls = np.exp(e), np.exp(li), np.exp(ls)
            fila.append(f'{ic_tab(e, li, ls)}; {pv(x.p)}')
            C[f'TI_{CLAVE_TI.get(mod, "otro")}_{t[11:]}'] = f'{ic_txt(e, li, ls)}, {p_txt(x.p)}'
        filas.append(fila)
    tabla('Theta/alpha ratio (TAR) and individual alpha frequency (IAF) compared with CN.', ['Outcome', 'n', 'AD vs CN', 'FTD vs CN'],
          filas, 'Linear models adjusted for age and sex, with HC3 standard errors. Each cell shows the difference from CN, or the ratio '
          'to CN for the log models, with its 95% CI; p.', 'TAR', True)

# S13. Sexo
sx = leer('sexo_10Hz.csv')
if sx is not None:
    filas = []
    for r in sx[sx.modelo.str.contains(r'\[log\(di\)\]')].itertuples():
        etq = r.modelo.replace('hombres', 'Men').replace('mujeres', 'Women').replace('interacción grupo x sexo', 'Group × sex interaction')
        etq = etq.replace(' [log(di)]', '')
        filas.append([etq, r.contraste.replace(' / ', '/'), ic_tab(r.estimacion, r.li, r.ls), pv(r.p)])
        if 'interacción' in r.modelo:
            C[f'sexo_inter_{r.contraste.replace(" / ", "_")}'] = f'{ic_txt(r.estimacion, r.li, r.ls)}, {p_txt(r.p)}'
        else:
            C[f'sexo_{"M" if "hombres" in r.modelo else "F"}_{r.contraste.replace(" / ", "_")}'] = f'{ic_txt(r.estimacion, r.li, r.ls)}, {p_txt(r.p)}'
    tabla('Exploratory analysis of sex: group contrasts at 10 Hz within each sex and group × sex interaction, log scale.',
          ['Model', 'Contrast', 'Ratio (95% CI)', 'p'], filas,
          'The interaction is the ratio in women divided by the ratio in men. Exploratory analysis, not adjusted for multiplicity.', 'sexo', True)

# S14. Pacientes y MMSE
pm2 = leer('pacientes_mmse_10Hz.csv')
if pm2 is not None:
    filas = []
    for r in pm2.itertuples():
        if r.escala == 'log':
            e, li, ls = np.exp(-r.estimacion_FTD_menos_AD), np.exp(-r.ls), np.exp(-r.li)
            efecto = 'AD/FTD ratio'
        else:
            e, li, ls = -r.estimacion_FTD_menos_AD, -r.ls, -r.li
            efecto = 'AD − FTD difference'
        filas.append(['Adjusted for MMSE' if r.con_mmse else 'Not adjusted for MMSE', 'Log' if r.escala == 'log' else 'Raw', efecto,
                      int(r.n), ic_tab(e, li, ls), pv(r.p)])
        C[f'pac_{r.escala}_{"mmse" if r.con_mmse else "sin"}'] = f'{ic_txt(e, li, ls)}, {p_txt(r.p)}'
    C['mmse_rho'] = f"Spearman ρ = {num(K['ad_mmse_rho'])}, {p_txt(K['ad_mmse_p'])}, n = {int(K['ad_mmse_n'])}"
    C['mmse_rho_parcial'] = f"partial ρ = {num(K['ad_mmse_rho_parcial'])}, {p_txt(K['ad_mmse_p_parcial'])}"
    tabla('Driving index at 10 Hz in the patients, with and without adjustment for MMSE.',
          ['Model', 'Scale', 'Effect', 'n', 'Estimate (95% CI)', 'p'], filas,
          'Linear models with age, sex and the number of clean epochs, HC3 standard errors. Within AD, the DI at 10 Hz and the MMSE: '
          f"{C['mmse_rho']}; adjusted for age, {C['mmse_rho_parcial']}.", 'pacientes', True)

# S15. Fiabilidad
fi = leer('fiabilidad.csv')
if fi is not None:
    filas = []
    for cond in ['5Hz', '10Hz', '15Hz', '20Hz', 'nostim']:
        x = fi[(fi.condicion == cond) & (fi.escala == 'log')]
        if not len(x):
            continue
        a = x[x.metodo == 'mitades, pares_impares'].iloc[0]
        b = x[x.metodo == 'mitades, primera_segunda'].iloc[0]
        c = x[x.metodo == 'componentes de varianza'].iloc[0]
        etq = 'No stimulation, index at 10 Hz' if cond == 'nostim' else cond.replace('Hz', ' Hz')
        filas.append([etq, int(a.n), ic_tab(a.icc_sb, a.icc_sb_li, a.icc_sb_ls), f'{num(a.icc_sb_boot_li)} to {num(a.icc_sb_boot_ls)}',
                      ic_tab(b.icc_sb, b.icc_sb_li, b.icc_sb_ls),
                      ic_tab(c.icc_1_epoca, c.icc_1_li, c.icc_1_ls), num(c.k_mediana, 0),
                      ic_tab(c.icc_k_mediana, c.icc_k_li, c.icc_k_ls), num(c.epocas_para_075, 1)])
        C[f'fiab_{cond}'] = ic_txt(a.icc_sb, a.icc_sb_li, a.icc_sb_ls)
        C[f'fiab_{cond}_abs'] = ic_abs(a.icc_sb, a.icc_sb_li, a.icc_sb_ls)
        C[f'fiab_{cond}_n'] = str(int(a.n))
        C[f'icc1_{cond}'] = ic_txt(c.icc_1_epoca, c.icc_1_li, c.icc_1_ls)
        C[f'k075_{cond}'] = num(c.epocas_para_075, 0)
        C[f'kmed_{cond}'] = num(c.k_mediana, 0)
    tabla('Reliability of the log driving index.', ['Condition', 'n', 'Odd/even halves, Spearman–Brown (95% CI)',
          'Odd/even, bootstrap 95% CI', 'First/second halves, Spearman–Brown (95% CI)', 'Single-epoch ICC(1) (95% CI)', 'Median epochs',
          'ICC at the median number of epochs (95% CI)', 'Epochs for 0.75'], filas,
          'Split halves in participants with at least two clean epochs, confidence intervals from Fisher z and from bootstrap '
          'resamples of participants. ICC(1) from a one-way '
          'analysis of variance, confidence intervals from bootstrap resamples of participants.', 'fiabilidad', True)

# S16. Clasificación completa
if cl is not None:
    filas = []
    for fs, etq in CONJ.items():
        for pca in (False, True):
            for m, nm in MODELOS.items():
                x = cl[(cl.features == fs) & (cl.model == m) & (cl.pca_90 == pca)]
                if len(x):
                    x = x.iloc[0]
                    filas.append([etq, 'PCA 90%' if pca else 'All features', nm.replace('ᵃ', ''),
                                  ic_tab(x.bal_acc, x.bal_acc_li, x.bal_acc_ls, 3), ic_tab(x.macro_f1, x.macro_f1_li, x.macro_f1_ls, 3),
                                  ic_tab(x.auc, x.auc_li, x.auc_ls, 3)])
    nota = 'PCA 90%, principal components explaining 90% of the variance, fitted within each training fold.'
    if mc is not None:
        nota += ' Exact McNemar test, combined vs resting set: ' + '; '.join(
            f'{MODELOS[r.model].replace("ᵃ", "")}, {C["mcnemar_" + r.model]}' for r in mc.itertuples()) + '.'
    tabla('Classification with all models and with dimensionality reduction.', ['Features', 'Input', 'Model',
          'Balanced accuracy (95% CI)', 'Macro-F1 (95% CI)', 'AUC (95% CI)'], filas, nota, 'clasificacion', True)

# S17. Marcadores de ojos
bl = leer('marcadores_ojos_bloques.csv')
if ojos is not None and bl is not None:
    con = ojos[ojos.n_marcadores_ojos > 0]
    C['N_CON_MARCADORES'] = str(len(con))
    C['N_APERTURA'] = str(int((con.primer_marcador_ojos == 'open eyes').sum()))
    sin = bl[~bl.marcador_previo & (bl.n_cambios_dentro == 0)]
    C['N_TRENES_SIN'] = str(len(sin))
    C['N_REG_SIN'] = str(sin['sub'].nunique())
    C['N_REGISTROS_OJOS'] = str(len(ojos))
    def mq(v, dd=1):
        v = pd.Series(v).dropna()
        return f'{num(v.median(), dd)} ({num(v.quantile(.25), dd)}–{num(v.quantile(.75), dd)})' if len(v) else 'NA'
    filas = []
    for f in FRECS:
        x = bl[bl.freq == f]
        con_tren = ojos[ojos[f'n_trenes_{f}Hz'] > 0]
        filas.append([f'{f} Hz', len(x), mq(x.duracion_s), int((x.n_cambios_dentro > 0).sum()), mq(x.t_abre_s), mq(x.t_cierra_s),
                      mq(con_tren[f'ec_s_{f}Hz']), mq(con_tren[f'eo_s_{f}Hz']), int((~x.marcador_previo & (x.n_cambios_dentro == 0)).sum())])
        C[f'ojos_ec_{f}'] = mq(con_tren[f'ec_s_{f}Hz'])
        C[f'ojos_eo_{f}'] = mq(con_tren[f'eo_s_{f}Hz'])
    C['ojos_t_abre'] = mq(bl.t_abre_s)
    C['ojos_t_cierra'] = mq(bl.t_cierra_s)
    C['ojos_duracion'] = mq(bl.duracion_s)
    tabla('Stimulation trains and eye-state markers in the photic recordings.', ['Frequency', 'Trains', 'Duration, s',
          'Trains with an eye-state change', 'Time to eye opening, s', 'Time to eye closure, s',
          'Eyes-closed time per recording, s', 'Eyes-open time per recording, s', 'Trains without any eye marker'], filas,
          'Medians (P25–P75). Times to eye opening and closure are measured from the onset of each train. Eyes-closed and eyes-open '
          'times are summed over the trains of each frequency, after the margins (0.5 s after train onset and 0.25 s around each '
          'change of eye state) and before artifact rejection. '
          f"The first eye-state marker was an opening in {C['N_APERTURA']} of {C['N_CON_MARCADORES']} recordings with markers.",
          'ojos', True)

# Salidas -------------------------------------------------------------------------------------------------------
for i, k in enumerate([k for k in ORDEN_SUP if k in T_SUP], 1):
    C[f'TS_{k}'] = f'S{i}'


def ts(texto):
    return re.sub(r'\{\{(TS_[A-Za-z0-9_]+)\}\}', lambda m: C.get(m.group(1), m.group(0)), texto)


for k in list(C):
    if k.startswith('TABLA_'):
        C[k] = ts(C[k])
pd.DataFrame(sorted(C.items()), columns=['clave', 'valor']).to_csv(os.path.join(RES, 'cifras_manuscrito.csv'), index=False)
open(os.path.join(RES, 'tablas_manuscrito.md'), 'w').write(ts('\n\n'.join(T_MAN)) + '\n')
open(os.path.join(RES, 'tablas_suplemento.md'), 'w').write(ts('\n\n'.join(T_SUP[k] for k in ORDEN_SUP if k in T_SUP)) + '\n')
print(f'{len(C)} cifras, {len(T_MAN)} tablas del artículo y {len(T_SUP)} del suplemento en {RES}')

if RELLENAR:
    texto = open(RELLENAR[0]).read()
    claves = set(re.findall(r'\{\{([A-Za-z0-9_]+)\}\}', texto)) - {'CORREO_CORRESPONDENCIA'}
    faltan = sorted(k for k in claves if k not in C)
    if faltan:
        sys.exit('Faltan cifras para: ' + ', '.join(faltan))
    for _ in range(2):   # las tablas traen a su vez claves TS_
        texto = re.sub(r'\{\{([A-Za-z0-9_]+)\}\}', lambda m: C.get(m.group(1), m.group(0)), texto)
    open(RELLENAR[1], 'w').write(texto)
    print(f'{RELLENAR[1]}: {len(claves)} claves reemplazadas')
