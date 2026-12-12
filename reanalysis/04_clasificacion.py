"""Clasificación LOSO del reanálisis (10-12-2026), con el error de la AUC corregido.

Repite los pasos 2 a 6 de code/pipeline_resting_loso.py con las características recalculadas de
ds006036 1.1.0 y ds004504 1.0.9, unidas por el identificador corregido. Cambios frente al original:
  - La AUC multiclase se calcula con las columnas de probabilidad en el mismo orden de clases que las etiquetas.
    En el original, XGBoost entregaba las probabilidades en el orden CN, AD, FTD y se comparaban con columnas en
    orden AD, CN, FTD (codigo/EEG_Resting_LOSO_Pipeline.ipynb, celda 14).
  - Se reportan exactitud balanceada, macro-F1 y AUC de todos los modelos, cada una con IC por bootstrap.
  - Se agrega, como análisis a posteriori, una reducción por componentes principales
    ajustada dentro de cada pliegue (90 % de la varianza), para el SVM-RBF y la red elástica.
  - La prueba de permutación se corre para la red elástica (el modelo del protocolo) y para el SVM-RBF.
  - Se agrega la prueba de la H5 del protocolo: permutación pareada por sujeto (5000) de la diferencia de
    exactitud balanceada entre el modelo combinado y el de reposo.
  - Se guarda la tabla de características para el suplemento.
Las características son las mismas del original: 42 de reposo y 186 fóticas. Las columnas nuevas del reanálisis
(índice sin estímulo y en reposo) no entran.

Uso, desde la raíz del repositorio (XGBoost necesita libomp; en macOS sin Homebrew sirve la de scikit-learn):
  SK=$(python -c "import sklearn, os; print(os.path.dirname(sklearn.__file__) + '/.dylibs')")
  DYLD_LIBRARY_PATH=$SK python reanalysis/04_clasificacion.py
"""
import os

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_v] = '1'
os.nice(max(0, 15 - os.nice(0)))   # prioridad baja, como nice -n 15. nice no sirve aquí: es un binario protegido
                                   # de macOS y borra DYLD_LIBRARY_PATH, que xgboost necesita para hallar libomp.

import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xgboost as xgb  # noqa: E402
from scipy.stats import binomtest  # noqa: E402
from sklearn.base import clone  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler, label_binarize  # noqa: E402
from sklearn.svm import SVC  # noqa: E402

warnings.filterwarnings('ignore')
AQUI = os.path.dirname(os.path.abspath(__file__))
DER = os.path.join(AQUI, 'derivados')
RES = os.path.join(AQUI, 'resultados')
CLASES = np.array(['AD', 'CN', 'FTD'])
MAPA_XGB = {'CN': 0, 'AD': 1, 'FTD': 2}          # codificación entera del original
INV_XGB = {v: k for k, v in MAPA_XGB.items()}
NPROC = 4
N_BOOT = int(os.environ.get('N_BOOT', 10000))   # se reducen solo para probar el código
N_PERM = int(os.environ.get('N_PERM', 500))
N_PERM_H5 = int(os.environ.get('N_PERM_H5', 5000))


def red_elastica():
    try:
        return LogisticRegression(penalty='elasticnet', solver='saga', l1_ratio=0.5, C=1.0, max_iter=5000,
                                  class_weight='balanced')
    except TypeError:
        return LogisticRegression(solver='saga', l1_ratio=0.5, C=1.0, max_iter=5000, class_weight='balanced')


def modelos():
    return {
        'LogReg_ElasticNet': red_elastica(),
        'SVM_RBF': SVC(kernel='rbf', C=1.0, gamma='scale', probability=True, class_weight='balanced', random_state=42),
        'RandomForest': RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=42,
                                               class_weight='balanced', n_jobs=1),
        'GradBoost': GradientBoostingClassifier(n_estimators=200, max_depth=3, learning_rate=0.05, random_state=42),
        'XGBoost': xgb.XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05, tree_method='hist',
                                     random_state=42, eval_metric='mlogloss', verbosity=0, n_jobs=1),
    }


def loso(X, y, modelo, pca=False):
    """Deja uno fuera. Devuelve predicciones y probabilidades con columnas en el orden de CLASES."""
    n = len(y)
    es_xgb = modelo == 'XGBoost'
    y_fit = np.array([MAPA_XGB[c] for c in y]) if es_xgb else y
    preds, probs = np.empty(n, dtype=object), np.full((n, 3), np.nan)
    for i in range(n):
        tr = np.arange(n) != i
        pasos = [('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())]
        if pca:
            pasos.append(('pca', PCA(n_components=0.90, svd_solver='full')))
        pasos.append(('clf', clone(modelos()[modelo])))
        pipe = Pipeline(pasos).fit(X[tr], y_fit[tr])
        p = pipe.predict_proba(X[i:i + 1])[0]
        clases = [INV_XGB[int(c)] for c in pipe.classes_] if es_xgb else list(pipe.classes_)
        for j, c in enumerate(clases):
            probs[i, list(CLASES).index(c)] = p[j]
        pr = pipe.predict(X[i:i + 1])[0]
        preds[i] = INV_XGB[int(pr)] if es_xgb else pr
    return preds.astype(str), probs


def metricas(y, preds, probs):
    auc = roc_auc_score(label_binarize(y, classes=CLASES), probs, average='macro')
    return balanced_accuracy_score(y, preds), f1_score(y, preds, average='macro'), auc


def bootstrap(y, preds, probs, seed=42):
    rng = np.random.default_rng(seed)
    n = len(y)
    bal, f1, auc = [], [], []
    for b in range(N_BOOT):
        i = rng.choice(n, n, replace=True)
        if len(np.unique(y[i])) < 3:
            continue
        bal.append(balanced_accuracy_score(y[i], preds[i]))
        if b < 2000:
            f1.append(f1_score(y[i], preds[i], average='macro'))
            auc.append(roc_auc_score(label_binarize(y[i], classes=CLASES), probs[i], average='macro'))
    return [np.percentile(v, [2.5, 97.5]) for v in (bal, f1, auc)]


def permutacion_pareada(y, pa, pb, seed=20261210):
    """H5 del protocolo: permutación por sujeto de Δ = exactitud balanceada de b menos la de a.

    En cada permutación se intercambian al azar, sujeto por sujeto, las predicciones de los dos modelos. Es el
    análogo del McNemar para la exactitud balanceada. Devuelve Δ, p unilateral (Δ > 0) y p bilateral.
    """
    rng = np.random.default_rng(seed)
    obs = balanced_accuracy_score(y, pb) - balanced_accuracy_score(y, pa)
    nul = np.empty(N_PERM_H5)
    for i in range(N_PERM_H5):
        s = rng.random(len(y)) < 0.5
        nul[i] = balanced_accuracy_score(y, np.where(s, pa, pb)) - balanced_accuracy_score(y, np.where(s, pb, pa))
    return obs, (np.sum(nul >= obs) + 1) / (N_PERM_H5 + 1), (np.sum(np.abs(nul) >= abs(obs)) + 1) / (N_PERM_H5 + 1)


def tarea(args):
    X, y, fs, modelo, pca = args
    t = time.time()
    preds, probs = loso(X, y, modelo, pca)
    return fs, modelo, pca, preds, probs, time.time() - t


def tarea_perm(args):
    X, y, modelo, semillas = args
    out = []
    for s in semillas:
        yp = np.random.default_rng(s).permutation(y)
        preds, _ = loso(X, yp, modelo)
        out.append(balanced_accuracy_score(yp, preds))
    return out


def describir(nombre):
    """Descripción en inglés de cada característica, para la tabla del suplemento."""
    roi = {'post': 'posterior (O1, O2, P3, P4, Pz, P7, P8)', 'cent': 'central (C3, C4, Cz)',
           'front': 'frontal (Fp1, Fp2, F3, F4, F7, F8, Fz)'}
    banda = {'delta': '1-4 Hz', 'theta': '4-8 Hz', 'alpha': '8-13 Hz', 'beta': '13-30 Hz', 'gamma': '30-45 Hz'}
    p = nombre.split('_')
    if p[0] == 'rest':
        cond, r, med = 'Resting state, eyes closed (ds004504)', p[1], '_'.join(p[2:])
    else:
        cond, r, med = f'Photic stimulation at {p[2][:-2]} Hz, eyes-closed segments (ds006036)', p[1], '_'.join(p[3:])
    if med.startswith('P_'):
        d = f'absolute power, {med[2:]} band ({banda[med[2:]]})'
    elif med.startswith('Prel_'):
        d = f'relative power, {med[5:]} band ({banda[med[5:]]}) over 1-45 Hz'
    else:
        d = {'tar': 'theta/alpha power ratio', 'sfr': 'slow/fast ratio, (delta + theta)/(alpha + beta)',
             'IAF': 'individual alpha frequency, spectral peak in 7-13 Hz', 'alpha_peak_amp': 'power at the alpha peak',
             'di': 'driving index at the stimulation frequency', 'h2': 'driving index at the second harmonic',
             'h3': 'driving index at the third harmonic'}[med]
    return {'feature': nombre, 'condition': cond, 'region': roi[r], 'measure': d}


def main():
    global DER, RES
    if len(sys.argv) > 2:   # carpetas de entrada y salida distintas, para probar el código
        DER, RES = sys.argv[1], sys.argv[2]
    os.makedirs(RES, exist_ok=True)
    rest = pd.read_csv(os.path.join(DER, 'features_reposo_reposo.csv'))
    fot = pd.read_csv(os.path.join(DER, 'features_fotica_ica_regla.csv'))
    for d in (rest, fot):
        if 'excluido' in d.columns:
            d.drop(d.index[d.excluido.notna() & (d.excluido.astype(str) != '')], inplace=True)
    rest_cols = [c for c in rest.columns if c.startswith('rest_') and not c.endswith('_nep') and '_di_' not in c]
    fot_cols = [c for c in fot.columns if c.startswith(('post_', 'cent_', 'front_')) and '_nep' not in c and 'nostim' not in c]
    f2 = fot[['sub_id'] + fot_cols].rename(columns={c: f'photic_{c}' for c in fot_cols})
    df = rest[['sub_id', 'group'] + rest_cols].merge(f2, on='sub_id', how='inner')
    y = df.group.map({'A': 'AD', 'C': 'CN', 'F': 'FTD'}).values.astype(str)
    sets = {'rest_only': rest_cols, 'photic_only': [f'photic_{c}' for c in fot_cols]}
    sets['combined'] = sets['rest_only'] + sets['photic_only']
    print(f'Sujetos con reposo y fótica: {len(df)} {dict(zip(*np.unique(y, return_counts=True)))} | características: '
          f'reposo {len(rest_cols)}, fóticas {len(fot_cols)}', flush=True)
    pd.DataFrame([describir(c) for c in rest_cols] + [describir(f'photic_{c}') for c in fot_cols]).to_csv(
        os.path.join(RES, 'tabla_caracteristicas.csv'), index=False)

    tareas = [(df[cols].values.astype(float), y, fs, m, False) for fs, cols in sets.items() for m in modelos()]
    tareas += [(df[cols].values.astype(float), y, fs, m, True) for fs, cols in sets.items()
               for m in ('SVM_RBF', 'LogReg_ElasticNet')]
    filas, pred = [], {}
    t0 = time.time()
    with ProcessPoolExecutor(NPROC) as ex:
        for fs, m, pca, preds, probs, dt in ex.map(tarea, tareas):
            bal, f1, auc = metricas(y, preds, probs)
            (bl, bh), (fl, fh), (al, ah) = bootstrap(y, preds, probs)
            filas.append(dict(features=fs, model=m, pca_90=pca, bal_acc=bal, bal_acc_li=bl, bal_acc_ls=bh, macro_f1=f1,
                              macro_f1_li=fl, macro_f1_ls=fh, auc=auc, auc_li=al, auc_ls=ah, n=len(y)))
            pred[(fs, m, pca)] = preds
            print(f'  {fs:>11} | {m:>17} | PCA {pca!s:>5} | bal {bal:.3f} [{bl:.3f}, {bh:.3f}] | F1 {f1:.3f} | '
                  f'AUC {auc:.3f} [{al:.3f}, {ah:.3f}] | {dt:.0f} s | total {time.time() - t0:.0f} s', flush=True)
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(RES, 'clasificacion_loso.csv'), index=False)
    pd.DataFrame({'sub_id': df.sub_id, 'grupo': y, **{f'{fs}|{m}|pca{int(p)}': v for (fs, m, p), v in pred.items()}}).to_csv(
        os.path.join(RES, 'clasificacion_predicciones.csv'), index=False)

    print('\nMcNemar exacto, reposo frente a combinado', flush=True)
    mc = []
    for m in ('SVM_RBF', 'LogReg_ElasticNet'):
        cr, cc = pred[('rest_only', m, False)] == y, pred[('combined', m, False)] == y
        b01, b10 = int(np.sum(~cr & cc)), int(np.sum(cr & ~cc))
        p = binomtest(min(b01, b10), b01 + b10, 0.5).pvalue if b01 + b10 else 1.0
        mc.append(dict(model=m, ambos_bien=int(np.sum(cr & cc)), ambos_mal=int(np.sum(~cr & ~cc)), solo_combinado=b01,
                       solo_reposo=b10, p_exacta=p))
        print('  ', mc[-1], flush=True)
    pd.DataFrame(mc).to_csv(os.path.join(RES, 'clasificacion_mcnemar.csv'), index=False)

    print(f'\nH5 del protocolo: permutación pareada por sujeto ({N_PERM_H5} intercambios), combinado frente a reposo', flush=True)
    h5 = []
    for m in ('LogReg_ElasticNet', 'SVM_RBF'):
        d, p1, p2 = permutacion_pareada(y, pred[('rest_only', m, False)], pred[('combined', m, False)])
        h5.append(dict(model=m, delta=d, p_unilateral=p1, p_bilateral=p2, n_perm=N_PERM_H5, delta_al_menos_005=bool(d >= 0.05)))
        print('  ', h5[-1], flush=True)
    pd.DataFrame(h5).to_csv(os.path.join(RES, 'clasificacion_H5_permutacion_pareada.csv'), index=False)

    # H4 del protocolo: red elástica solo con rasgos fóticos frente al azar. Se agrega el conjunto combinado con los
    # dos modelos del primer análisis.
    print(f'\nPermutación ({N_PERM} etiquetados al azar): H4 (fóticos, red elástica) y conjunto combinado', flush=True)
    pm = []
    for fs, m in (('photic_only', 'LogReg_ElasticNet'), ('combined', 'LogReg_ElasticNet'), ('combined', 'SVM_RBF')):
        X = df[sets[fs]].values.astype(float)
        t = time.time()
        semillas = np.array_split(np.arange(N_PERM) + 1000, NPROC)
        with ProcessPoolExecutor(NPROC) as ex:
            nulo = np.concatenate([np.array(r) for r in ex.map(tarea_perm, [(X, y, m, s) for s in semillas])])
        obs = res.query('features == @fs and model == @m and not pca_90').bal_acc.iloc[0]
        p = (np.sum(nulo >= obs) + 1) / (len(nulo) + 1)
        pm.append(dict(features=fs, model=m, observada=obs, nulo_media=nulo.mean(), nulo_de=nulo.std(), p=p, n_perm=len(nulo)))
        np.save(os.path.join(RES, f'permutacion_nulo_{fs}_{m}.npy'), nulo)
        print(f'   {fs} | {m}: observada {obs:.3f} | nulo {nulo.mean():.3f} (DE {nulo.std():.3f}) | p = {p:.4f} | '
              f'{time.time() - t:.0f} s', flush=True)
    pd.DataFrame(pm).to_csv(os.path.join(RES, 'clasificacion_permutacion.csv'), index=False)


if __name__ == '__main__':
    main()
