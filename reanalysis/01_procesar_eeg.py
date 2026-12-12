"""Procesa los EEG crudos de OpenNeuro para el reanálisis de la versión 2.0.0 del repositorio (10-12-2026).

Dos modos.
  fotica   ds006036 1.1.0 (estimulación fótica). Tres variantes sobre el mismo registro filtrado.
           ica_regla      El pipeline del artículo (code/pipeline_photic.py): interpolación de
                          canales malos, ICA Infomax extendido de 15 componentes y la regla que conserva los
                          componentes con pico a menos de 1,5 Hz de 5, 10, 15 o 20 Hz. Es el análisis principal.
           ica_sin_regla  El mismo ICA, quitando todos los componentes candidatos (sin la regla). Responde a B2.
           minimo         Solo los filtros, sin interpolación ni ICA, como codigo/process_valid.py. Responde a B2.
           En cada variante calcula las características de cada bloque con ojos cerrados (las columnas de
           features_ica.csv), el mismo índice en los tramos con ojos cerrados y sin estímulo que quedan entre los
           bloques (control de B1) y el espectro de cada época de 2 s de la región posterior (fiabilidad).
           Sobre el registro de ica_regla calcula además las sensibilidades del protocolo
           (protocolo/03_protocolo_metodologico.md, secciones 3 y 8) que el manuscrito no reportó:
           epoca_1s, epoca_4s      épocas de 1 y 4 s en vez de 2 s
           ref_promedio            referencia promedio
           umbral_200              umbral de rechazo de 200 µV en vez de 150 µV
           ojos_ambos              ojos abiertos y cerrados dentro del bloque (la definición primaria del protocolo)
           rechazo_protocolo       los cuatro criterios automáticos de rechazo del protocolo
           En todas las variantes guarda también la amplitud en la frecuencia de estímulo en la región de la H1
           (O1, O2, Pz, P3, P4), columnas h1_*, y las épocas antes del rechazo (*_nep_total).
  reposo   ds004504 1.0.9 (reposo con ojos cerrados), con el pipeline de code/pipeline_resting_loso.py,
           más el mismo índice a 5, 10, 15 y 20 Hz en la región posterior (segundo control de B1) y el espectro de
           cada época.
  derivados  Los derivados preprocesados por los autores de ds006036 1.1.0 (derivatives/eeglab: filtro de 0,5 a
           45 Hz, referencia A1-A2, ASR e ICA con ICLabel, según el README del conjunto), para el análisis del
           protocolo sobre los derivados. No se vuelve a filtrar, interpolar ni correr ICA: se renombran los canales
           y se calculan las mismas características de los bloques que en el análisis principal. El ASR quitó
           tramos de cada registro y, con ellos, los marcadores que caían adentro (en sub-001 se perdieron un
           «open eyes» y un «closed eyes», 10-12-2026). Por eso los eventos del events.tsv crudo se llevan al eje
           de tiempo del derivado con las marcas «boundary», cuya duración es la del tramo quitado; un evento que
           caía en un tramo quitado queda en el corte. La correspondencia se comprueba con todas las marcas que
           conserva el derivado, de estímulo y de ojos: cada una se compara con el evento crudo llevado de la misma
           etiqueta que quede más cerca (desfase_max_s, 11-12-2026). Quedan fuera, y se cuentan, las marcas del
           equipo de registro con caracteres dañados (como «PAT 2 … CAL»), que el events.tsv crudo no trae.

Las funciones de segmentación, rechazo de épocas, detección de canales malos y cálculo del índice se importan de
los scripts publicados, no se reescriben. Cada sujeto se guarda al terminar en derivados/por_sujeto/, así que una
corrida cortada se retoma donde iba. Usa 4 procesos de un hilo cada uno, con prioridad baja (nice 15).

Uso, desde la raíz del repositorio (el modo reposo importa xgboost, que necesita libomp; en macOS sin
Homebrew sirve la copia que trae scikit-learn):
  SK=$(python -c "import sklearn, os; print(os.path.dirname(sklearn.__file__) + '/.dylibs')")
  DYLD_LIBRARY_PATH=$SK python reanalysis/01_procesar_eeg.py fotica [sub-001 ...]
"""
import os

for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_v] = '1'
os.nice(max(0, 15 - os.nice(0)))   # prioridad baja, como nice -n 15. nice no sirve aquí: es un binario protegido
                                   # de macOS y borra DYLD_LIBRARY_PATH, que xgboost necesita para hallar libomp.

import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

warnings.filterwarnings('ignore')
import mne  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from mne.preprocessing import ICA  # noqa: E402
from scipy.signal import welch  # noqa: E402
from scipy.stats import kurtosis  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
sys.path.insert(0, os.path.join(RAIZ, 'code'))
import pipeline_photic as pp  # noqa: E402

mne.set_log_level('ERROR')
DATOS = os.path.join(RAIZ, 'data', 'openneuro')
DER = os.path.join(AQUI, 'derivados')
FRECS = (5, 10, 15, 20)
NPROC = 4
F_MAX_EPOCA = 45.0
OJOS = ('open eyes', 'closed eyes')
H1_ROI = ['O1', 'O2', 'Pz', 'P3', 'P4']   # región de la H1 del protocolo (la posterior del pipeline suma P7 y P8)


def participantes(ruta):
    p = pd.read_csv(ruta, sep='\t', encoding='utf-8-sig')
    p.columns = [c.replace('\xa0', '').strip() for c in p.columns]
    for c in ('participant_id', 'Group', 'Gender'):
        p[c] = p[c].astype(str).str.strip()
    return p.set_index('participant_id')


def eventos(ruta):
    ev = pd.read_csv(ruta, sep='\t')
    if 'value' not in ev.columns and 'trial_type' in ev.columns:
        # La 1.0.7 renombró la columna; los tiempos y las etiquetas que usa el pipeline no cambiaron.
        ev = ev.rename(columns={'trial_type': 'value'})
    ev['value'] = ev['value'].astype(str).str.strip()
    return ev


def preparar(raw):
    """Filtros, nombres 10-20 actuales y montaje, como pipeline_photic.preprocess_and_ica."""
    raw.filter(1.0, 45.0, fir_design='firwin', verbose=False)
    raw.notch_filter(freqs=[50], notch_widths=1, verbose=False)
    rn = {k: v for k, v in {'T3': 'T7', 'T4': 'T8', 'T5': 'P7', 'T6': 'P8'}.items() if k in raw.ch_names}
    if rn:
        raw.rename_channels(rn)
    raw.set_montage(mne.channels.make_standard_montage('standard_1020'), on_missing='ignore', verbose=False)
    return raw


def ica_y_candidatos(raw):
    ica = ICA(n_components=15, method='infomax', fit_params=dict(extended=True), random_state=42, max_iter=200,
              verbose=False)
    ica.fit(raw)
    eog, _ = ica.find_bads_eog(raw, ch_name=['Fp1', 'Fp2'], threshold=2.5, verbose=False)
    try:
        mus, _ = ica.find_bads_muscle(raw, threshold=0.5, verbose=False)
    except Exception:
        mus = []
    return ica, list(set(eog + mus))


def regla_protectora(ica, raw, cand, stim=FRECS):
    """Componentes que sí se quitan con la regla de pipeline_photic.py (líneas 181-193)."""
    if not cand:
        return []
    src = ica.get_sources(raw).get_data()
    sf = raw.info['sfreq']
    quitar = []
    for c in cand:
        fc, pc = welch(src[c], fs=sf, nperseg=int(2 * sf))
        banda = (fc >= 1) & (fc <= 30)
        pico = fc[np.argmax(pc[banda]) + np.where(banda)[0][0]]
        if not any(abs(pico - s) < 1.5 for s in stim):
            quitar.append(c)
    return quitar


def psd_epocas(limpio, sf):
    """Espectro de cada época de 2 s, promediado sobre los canales de la región.

    Su promedio sobre épocas es el espectro de Welch que usa features_spectral (ventanas de 2 s sin solapamiento).
    """
    n = int(2 * sf)
    nep = limpio.shape[1] // n
    x = limpio[:, :nep * n].reshape(limpio.shape[0], nep, n)
    f, p = welch(x, fs=sf, nperseg=n, noverlap=0, axis=-1)
    return p[:, :, f <= F_MAX_EPOCA].mean(axis=0).astype(np.float32)


def rasgos_nsec(limpio, sf, f, nsec):
    """Índice y TAR con ventanas de nsec segundos, con las fórmulas de pp.features_spectral (que fija 2 s)."""
    fr, p = welch(limpio, fs=sf, nperseg=int(nsec * sf), noverlap=0)
    pa = p.mean(axis=0)
    ip = np.argmin(np.abs(fr - f))
    m = (fr >= f - 2) & (fr <= f + 2) & (np.abs(fr - f) > 0.5)
    th, al = np.sum(pa[(fr >= 4) & (fr <= 8)]), np.sum(pa[(fr >= 8) & (fr <= 13)])
    return {'di': pa[ip] / np.median(pa[m]), 'tar': th / al if al > 0 else np.nan}


def rechazo_protocolo(r, segs, sf, ev, chs, nsec=2):
    """Rechazo de épocas como lo planeó el protocolo (sección 3, criterios a-d), mirando todos los canales EEG.

    a) pico a pico > 150 µV (200 µV en Fp1 y Fp2); b) más de 75 µV entre muestras consecutivas (solo entre muestras
    contiguas en el registro); c) curtosis > 5 (curtosis de Pearson, que vale 3 en una normal); d) un marcador
    «eye movement» dentro de la época. Las épocas se cortan igual que en pp.reject_epochs, sobre los tramos unidos.
    """
    if not segs:
        return None, 0, 0
    eeg = mne.pick_types(r.info, eeg=True)
    nombres = np.array([r.ch_names[i] for i in eeg])
    x_all = r.get_data(picks=eeg)
    idx = np.concatenate([np.arange(int(s * sf), int(e * sf)) for s, e in segs])
    n = int(nsec * sf)
    nep = len(idx) // n
    if nep == 0:
        return None, 0, 0
    umbral = np.where(np.isin(nombres, ['Fp1', 'Fp2']), 200e-6, 150e-6)
    mov = np.round(ev.onset[ev.value == 'eye movement'].values * sf).astype(int)
    roi = np.isin(nombres, chs)
    keep = []
    for i in range(nep):
        ii = idx[i * n:(i + 1) * n]
        x = x_all[:, ii]
        if np.any(np.ptp(x, axis=1) > umbral):
            continue
        if np.any(np.abs(np.diff(x, axis=1))[:, np.diff(ii) == 1] > 75e-6):
            continue
        if np.any(kurtosis(x, axis=1, fisher=False) > 5):
            continue
        if np.isin(mov, ii).any():
            continue
        keep.append(i)
    if not keep:
        return None, 0, nep
    return np.concatenate([x_all[roi][:, idx[i * n:(i + 1) * n]] for i in keep], axis=1), len(keep), nep


def bloques(r, ev, sf, epocas=None, nsec=2, thr=150e-6, estados=('closed',), rechazo='pipeline'):
    """Lo mismo que el bucle de pipeline_photic.process_subject, más el espectro por época de la región posterior.

    Con los valores por defecto da exactamente las columnas de features_ica.csv. Los argumentos cambian la longitud
    de época, el umbral, los estados oculares o el rechazo, para las sensibilidades del protocolo. Agrega la
    amplitud en la frecuencia de estímulo en la región de la H1 (µV/√Hz) y las épocas antes del rechazo.
    """
    out = {}
    for f in FRECS:
        segs = sorted(s for e in estados for s in pp.segments(ev, f, e))
        total = sum(e - s for s, e in segs)
        out[f'secs_{f}Hz'] = total
        if total < 2:
            continue
        for roi, chs in {**pp.ROIS, 'h1': H1_ROI}.items():
            picks = mne.pick_channels(r.ch_names, include=chs)
            if len(picks) == 0:
                continue
            if rechazo == 'protocolo':
                limpio, nk, nt = rechazo_protocolo(r, segs, sf, ev, chs, nsec)
            else:
                limpio, nk, nt = pp.reject_epochs(pp.cat_data(segs, r.get_data(picks=picks), sf), thr=thr, nsec=nsec,
                                                  sfreq=sf)
            out[f'{roi}_{f}Hz_nep_total'] = nt
            if limpio is None:
                continue
            out[f'{roi}_{f}Hz_nep'] = nk
            if roi == 'h1':
                fr, p = welch(limpio, fs=sf, nperseg=int(nsec * sf), noverlap=0)
                out[f'h1_{f}Hz_amp'] = float(np.sqrt(p.mean(axis=0)[np.argmin(np.abs(fr - f))]) * 1e6)
                continue
            ft = pp.features_spectral(limpio, sf, target=f) if nsec == 2 else rasgos_nsec(limpio, sf, f, nsec)
            if ft:
                out.update({f'{roi}_{f}Hz_{k}': v for k, v in ft.items()})
            if roi == 'post' and epocas is not None:
                epocas[f'{f}Hz'] = psd_epocas(limpio, sf)
    return out


def tramos_sin_estimulo(ev, sf, n, margen=1.0, buf_ojos=0.25, cola=15.0):
    """Tramos con ojos cerrados y sin estímulo dentro de la parte fótica del registro.

    La parte fótica va desde el inicio del primer bloque hasta 15 s después del fin del último, o hasta el primer
    marcador de otro tipo que aparezca después, lo que llegue antes. Se quitan los bloques de estimulación hasta
    1 s después de su fin, 1 s alrededor de cada pulso y de cada marcador de otro tipo (movimientos, deglución,
    habla) y 0,25 s alrededor de cada cambio de ojos. Antes del primer evento de ojos se asumen ojos cerrados, como
    en pipeline_photic.get_eye_state.
    """
    es_foto = ev.value.str.fullmatch(r'PHOTO \d+Hz')
    fot = ev[es_foto]
    if fot.empty:
        return []
    t = np.arange(n) / sf

    def idx(s):
        return int(np.clip(round(s * sf), 0, n))

    bloq = [(o, pp.detect_block_end(ev, o, int(v.split()[1][:-2]))) for o, v in zip(fot.onset, fot.value)]
    fin_ult = max(b for _, b in bloq)
    otros = ev[~es_foto & ~ev.value.isin(OJOS + ('Photo/HV mark',))]
    despues = otros.onset[otros.onset > fin_ult]
    fin = min(fin_ult + cola, despues.min() if len(despues) else np.inf, t[-1])
    ok = (t >= fot.onset.min()) & (t <= fin)
    ojos = ev[ev.value.isin(OJOS)].sort_values('onset')
    cerrado = np.ones(n, bool)
    for o, v in zip(ojos.onset, ojos.value):
        cerrado[idx(o):] = v == 'closed eyes'
    ok &= cerrado
    for o in ojos.onset:
        ok[idx(o - buf_ojos):idx(o + buf_ojos)] = False
    for a, b in bloq:
        ok[idx(a):idx(b + margen)] = False
    for p in ev.onset[ev.value == 'Photo/HV mark']:
        ok[idx(p - margen):idx(p + margen)] = False
    for o in otros.onset:
        ok[idx(o - margen):idx(o + margen)] = False
    d = np.diff(np.r_[0, ok.astype(np.int8), 0])
    ini, fi = np.where(d == 1)[0], np.where(d == -1)[0]
    return [(a / sf, b / sf) for a, b in zip(ini, fi) if (b - a) / sf > 0.5]


def sin_estimulo(r, ev, sf, epocas):
    segs = tramos_sin_estimulo(ev, sf, r.n_times)
    out = {'secs_nostim': sum(e - s for s, e in segs)}
    if out['secs_nostim'] < 2:
        return out
    picks = mne.pick_channels(r.ch_names, include=pp.ROIS['post'])
    limpio, nk, _ = pp.reject_epochs(pp.cat_data(segs, r.get_data(picks=picks), sf), sfreq=sf)
    if limpio is None:
        return out
    out['post_nostim_nep'] = nk
    ft = pp.features_spectral(limpio, sf)
    if ft:
        out.update({f'post_nostim_{k}': v for k, v in ft.items()})
    for f in FRECS:
        ft = pp.features_spectral(limpio, sf, target=f)
        if ft and 'di' in ft:
            out[f'post_nostim_di_{f}Hz'] = ft['di']
    epocas['nostim'] = psd_epocas(limpio, sf)
    return out


def procesar_fotica(sub):
    base = os.path.join(DATOS, 'ds006036', sub, 'eeg', f'{sub}_task-photomark')
    raw = preparar(mne.io.read_raw_eeglab(base + '_eeg.set', preload=True, verbose=False))
    ev = eventos(base + '_events.tsv')
    sf = raw.info['sfreq']
    info = {'dur_s': float(raw.times[-1])}
    variantes = {'minimo': raw.copy()}
    bads = pp.detect_bad_channels(raw)
    info['n_bad_ch'] = len(bads)
    if len(bads) <= 4:
        if bads:
            raw.info['bads'] = bads
            raw.interpolate_bads(reset_bads=True, verbose=False)
        ica, cand = ica_y_candidatos(raw)
        quitar = regla_protectora(ica, raw, cand)
        info.update(n_ica_cand=len(cand), n_ica_excl=len(quitar))
        for nombre, excl in (('ica_regla', quitar), ('ica_sin_regla', cand)):
            r = raw.copy()
            ica.exclude = list(excl)
            ica.apply(r, verbose=False)
            variantes[nombre] = r
    else:
        info['excluido'] = f'too_many_bad:{len(bads)}'
    feats, epocas = {}, {}
    for nombre, r in variantes.items():
        epocas[nombre] = {}
        feats[nombre] = {**bloques(r, ev, sf, epocas[nombre]), **sin_estimulo(r, ev, sf, epocas[nombre])}
    if 'ica_regla' in variantes:   # sensibilidades del protocolo, sobre el registro del análisis principal
        r = variantes['ica_regla']
        for nombre, kw in {'epoca_1s': dict(nsec=1), 'epoca_4s': dict(nsec=4), 'umbral_200': dict(thr=200e-6),
                           'ojos_ambos': dict(estados=('closed', 'open')),
                           'rechazo_protocolo': dict(rechazo='protocolo')}.items():
            feats[nombre] = bloques(r, ev, sf, **kw)
        feats['ref_promedio'] = bloques(r.copy().set_eeg_reference('average', projection=False, verbose=False), ev, sf)
    return dict(info=info, feats=feats, epocas=epocas)


def eventos_en_derivado(ev, anot):
    """Lleva los eventos del crudo al eje de tiempo del derivado. Una marca «boundary» en el instante b del derivado,
    con duración L, es un tramo de L segundos del crudo que el ASR quitó."""
    cortes = sorted((o, d) for o, x, d in zip(anot.onset, anot.description, anot.duration) if x.strip() == 'boundary')
    tramos, acum = [], 0.0
    for b, largo in cortes:
        tramos.append((b + acum, b + acum + largo, b))
        acum += largo

    def mapear(t):
        quitado = 0.0
        for ini, fin, b in tramos:
            if t >= fin:
                quitado += fin - ini
            elif t >= ini:
                return b
            else:
                break
        return t - quitado
    ev = ev.copy()
    ev['onset'] = [mapear(t) for t in ev.onset]
    return ev, acum


def procesar_derivado(sub):
    base = os.path.join(DATOS, 'ds006036', 'derivatives', 'eeglab', sub, 'eeg', f'{sub}_task-photomark_eeg.set')
    raw = mne.io.read_raw_eeglab(base, preload=True, verbose=False)
    rn = {k: v for k, v in {'T3': 'T7', 'T4': 'T8', 'T5': 'P7', 'T6': 'P8'}.items() if k in raw.ch_names}
    if rn:
        raw.rename_channels(rn)
    raw.set_montage(mne.channels.make_standard_montage('standard_1020'), on_missing='ignore', verbose=False)
    crudo = os.path.join(DATOS, 'ds006036', sub, 'eeg', f'{sub}_task-photomark')
    ev, quitado = eventos_en_derivado(eventos(crudo + '_events.tsv'), raw.annotations)
    dur_crudo = mne.io.read_raw_eeglab(crudo + '_eeg.set', preload=False, verbose=False).times[-1]
    # Control del mapeo (11-12-2026): cada marca que conserva el derivado (estímulo, ojos y demás, sin «boundary»)
    # se compara con el evento crudo llevado de la misma etiqueta que quede más cerca. Cuando la ASR borró marcas,
    # el derivado tiene menos y el emparejamiento por orden no sirve. Las etiquetas que el events.tsv crudo no trae
    # (marcas del equipo con caracteres dañados) no tienen con qué compararse y se cuentan aparte.
    llevados = [(o, str(x).strip()) for o, x in zip(ev.onset, ev.value)]
    crudas = {x for _, x in llevados}
    todas = [(o, x.strip()) for o, x in zip(raw.annotations.onset, raw.annotations.description)
             if x.strip() != 'boundary']
    propios = [(o, x) for o, x in todas if x in crudas]
    difs = [min(abs(o - t) for t, y in llevados if y == x) for o, x in propios]
    n_est = lambda marcas: sum(x.startswith('PHOTO ') for _, x in marcas)   # noqa: E731
    info = {'dur_s': float(raw.times[-1]), 'dur_crudo_s': float(dur_crudo), 'quitado_asr_s': float(quitado),
            'n_cortes_asr': int(sum(x.strip() == 'boundary' for x in raw.annotations.description)),
            'n_estimulo_crudo': n_est(llevados), 'n_estimulo_derivado': n_est(propios),
            'n_marcas_crudo': len(llevados), 'n_marcas_derivado': len(propios),
            'n_marcas_sin_etiqueta_cruda': len(todas) - len(propios),
            'desfase_max_s': float(max(difs, default=np.nan))}
    return dict(info=info, feats={'autores': bloques(raw, ev, raw.info['sfreq'])}, epocas={})


def procesar_reposo(sub):
    import pipeline_resting_loso as pr   # importa xgboost; ver «Uso»
    fp = os.path.join(DATOS, 'ds004504', sub, 'eeg', f'{sub}_task-eyesclosed_eeg.set')
    raw = preparar(mne.io.read_raw_eeglab(fp, preload=True, verbose=False))
    sf = raw.info['sfreq']
    info = {'dur_s': float(raw.times[-1])}
    bads = pr.detect_bad_channels(raw)
    info['n_bad_ch'] = len(bads)
    if len(bads) > 4:
        info['excluido'] = f'bads:{len(bads)}'
        return dict(info=info, feats={}, epocas={})
    if bads:
        raw.info['bads'] = bads
        raw.interpolate_bads(reset_bads=True, verbose=False)
    ica, cand = ica_y_candidatos(raw)
    ica.exclude = cand
    ica.apply(raw, verbose=False)
    info['n_ica_excl'] = len(cand)
    out, epocas = {}, {}
    for roi, chs in pr.ROIS.items():
        picks = mne.pick_channels(raw.ch_names, include=chs)
        if len(picks) == 0:
            continue
        limpio, nk, _ = pr.reject_epochs_2s(raw.get_data(picks=picks), sfreq=sf)
        if limpio is None:
            continue
        out[f'rest_{roi}_nep'] = nk
        ft = pr.features_rest(limpio, sf)
        if ft:
            out.update({f'rest_{roi}_{k}': v for k, v in ft.items()})
        if roi == 'post':
            for f in FRECS:
                d = pp.features_spectral(limpio, sf, target=f)
                if d and 'di' in d:
                    out[f'rest_post_di_{f}Hz'] = d['di']
            epocas['rest'] = psd_epocas(limpio, sf)
    return dict(info=info, feats={'reposo': out}, epocas={'reposo': epocas})


def trabajo(modo, sub, carpeta):
    t = time.time()
    try:
        res = {'fotica': procesar_fotica, 'reposo': procesar_reposo, 'derivados': procesar_derivado}[modo](sub)
    except Exception as e:   # no se guarda: la próxima corrida lo reintenta
        return f'ERROR {e.__class__.__name__}: {str(e)[:150]}'
    with open(os.path.join(carpeta, f'{sub}.pkl'), 'wb') as fh:
        pickle.dump(res, fh)
    return f"{res['info'].get('excluido', 'ok')} ({time.time() - t:.0f} s)"


def reunir(modo, part, carpeta):
    filas, ep = {}, {}
    for s in part.index:
        ruta = os.path.join(carpeta, f'{s}.pkl')
        if not os.path.exists(ruta):
            continue
        r = pickle.load(open(ruta, 'rb'))
        meta = {'sub_id': s, 'group': part.at[s, 'Group'], 'sex': part.at[s, 'Gender'], 'age': int(part.at[s, 'Age']),
                'mmse': int(str(part.at[s, 'MMSE']).strip()), **r['info']}
        variantes = r['feats'] or {('minimo' if modo == 'fotica' else 'reposo'): {}}
        for var, feats in variantes.items():
            filas.setdefault(var, []).append({**meta, **feats})
        for var, conds in r['epocas'].items():
            for cond, arr in conds.items():
                ep[f'{var}/{s}/{cond}'] = arr
    for var, fl in filas.items():
        df = pd.DataFrame(fl)
        ruta = os.path.join(DER, f'features_{modo}_{var}.csv')
        df.to_csv(ruta, index=False)
        print(f'{ruta}: {len(df)} sujetos, {df.columns.size} columnas', flush=True)
    if not ep:
        return
    freqs = np.fft.rfftfreq(1000, 1 / 500)
    np.savez_compressed(os.path.join(DER, f'epocas_post_{modo}.npz'), freqs=freqs[freqs <= F_MAX_EPOCA], **ep)


def main():
    modo = sys.argv[1]
    ds = 'ds004504' if modo == 'reposo' else 'ds006036'
    part = participantes(os.path.join(DATOS, ds, 'participants.tsv'))
    carpeta = os.path.join(DER, 'por_sujeto', modo)
    os.makedirs(carpeta, exist_ok=True)
    elegidos = sys.argv[2:] or list(part.index)
    pendientes = [s for s in elegidos if not os.path.exists(os.path.join(carpeta, f'{s}.pkl'))]
    print(f'{modo}: mne {mne.__version__}, numpy {np.__version__} | {len(elegidos)} sujetos, '
          f'{len(pendientes)} por procesar', flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(min(NPROC, max(1, len(pendientes)))) as ex:
        fut = {ex.submit(trabajo, modo, s, carpeta): s for s in pendientes}
        for i, f in enumerate(as_completed(fut), 1):
            print(f'  {i}/{len(pendientes)} {fut[f]}: {f.result()} | {time.time() - t0:.0f} s', flush=True)
    if not sys.argv[2:]:
        reunir(modo, part, carpeta)


if __name__ == '__main__':
    main()
