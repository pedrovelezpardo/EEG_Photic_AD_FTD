"""Marcadores de ojos y duración de los bloques fóticos en ds006036 1.1.0 (10-12-2026).

El descriptor del conjunto dice que los participantes tenían los ojos abiertos, pero los registros traen marcadores
«open eyes» y «closed eyes». Este script describe, con los eventos de la versión 1.1.0 y con las mismas funciones del
pipeline (code/pipeline_photic.py), el estado de los ojos al empezar cada bloque, cuándo se abren y se
vuelven a cerrar, cuánto dura cada bloque y cuántos segundos con ojos cerrados y abiertos quedan por frecuencia y
participante. Solo lee los events.tsv; no toca la señal.

Uso, desde la raíz del repositorio:
  python reanalysis/06_marcadores_ojos.py
Salidas: resultados/marcadores_ojos_bloques.csv, resultados/marcadores_ojos_por_sujeto.csv y el resumen en pantalla.
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
sys.path.insert(0, os.path.join(RAIZ, 'code'))
import pipeline_photic as pp  # noqa: E402

DATOS = os.path.join(RAIZ, 'data', 'openneuro', 'ds006036')
SAL = os.path.join(AQUI, 'resultados')
FRECS = (5, 10, 15, 20)
OJOS = ('open eyes', 'closed eyes')


def leer_eventos(f):
    ev = pd.read_csv(f, sep='\t')
    if 'value' not in ev.columns and 'trial_type' in ev.columns:   # la 1.1.0 llama trial_type a la columna value
        ev = ev.rename(columns={'trial_type': 'value'})
    ev['value'] = ev['value'].astype(str).str.strip()
    return ev


def main():
    os.makedirs(SAL, exist_ok=True)
    archivos = sorted(glob.glob(os.path.join(DATOS, 'sub-*', 'eeg', '*_events.tsv')))
    bloques, sujetos = [], []
    for f in archivos:
        sub = os.path.basename(f).split('_')[0]
        ev = leer_eventos(f)
        ojos = ev[ev.value.isin(OJOS)].sort_values('onset')
        trenes = ev[ev.value.str.match(r'^PHOTO \d+Hz$')].sort_values('onset')
        fila = {'sub': sub, 'n_marcadores_ojos': len(ojos),
                'primer_tren_s': trenes.onset.iloc[0] if len(trenes) else np.nan,
                'primer_marcador_ojos': ojos.value.iloc[0] if len(ojos) else '',
                'frecuencias_tren': ' '.join(trenes.value.str.replace('PHOTO ', ''))}
        for fr in FRECS:
            fila[f'ec_s_{fr}Hz'] = sum(e - s for s, e in pp.segments(ev, fr, 'closed'))
            fila[f'eo_s_{fr}Hz'] = sum(e - s for s, e in pp.segments(ev, fr, 'open'))
            for o in ev.onset[ev.value == f'PHOTO {fr}Hz']:
                fin = pp.detect_block_end(ev, o, fr)
                dentro = ojos[(ojos.onset >= o) & (ojos.onset <= fin)]
                abre = dentro.onset[dentro.value == 'open eyes']
                t_abre = abre.iloc[0] - o if len(abre) else np.nan
                cierra = dentro.onset[(dentro.value == 'closed eyes') & (dentro.onset > (abre.iloc[0] if len(abre) else -np.inf))]
                bloques.append({'sub': sub, 'freq': fr, 'inicio_s': o, 'duracion_s': fin - o,
                                'estado_al_inicio': pp.get_eye_state(o, ev), 'marcador_previo': bool((ojos.onset <= o).any()),
                                'n_cambios_dentro': len(dentro), 't_abre_s': t_abre,
                                't_cierra_s': cierra.iloc[0] - o if len(cierra) else np.nan})
        for fr in FRECS:
            fila[f'n_trenes_{fr}Hz'] = int((ev.value == f'PHOTO {fr}Hz').sum())
        sujetos.append(fila)
    B, S = pd.DataFrame(bloques), pd.DataFrame(sujetos)
    B.to_csv(os.path.join(SAL, 'marcadores_ojos_bloques.csv'), index=False)
    S.to_csv(os.path.join(SAL, 'marcadores_ojos_por_sujeto.csv'), index=False)

    q = lambda x: f'mediana {np.nanmedian(x):.1f} (P25 {np.nanpercentile(x, 25):.1f}, P75 {np.nanpercentile(x, 75):.1f}; n = {np.isfinite(x).sum()})'
    print(f'Registros: {len(S)}; con marcadores de ojos: {(S.n_marcadores_ojos > 0).sum()}')
    print(f'Bloques a 5, 10, 15 y 20 Hz: {len(B)}')
    print('Estado al inicio del bloque:', B.estado_al_inicio.value_counts().to_dict(),
          '| con un marcador de ojos antes del inicio:', int(B.marcador_previo.sum()))
    print('Duración del bloque (s):', q(B.duracion_s.values))
    print('Primera apertura después del inicio (s):', q(B.t_abre_s.values))
    print('Cierre siguiente (s):', q(B.t_cierra_s.values))
    for fr in FRECS:
        ec, eo = S[f'ec_s_{fr}Hz'].values, S[f'eo_s_{fr}Hz'].values
        tot = ec + eo
        print(f'{fr} Hz | ojos cerrados (s) {q(ec)} | ojos abiertos (s) {q(eo)} | fracción cerrada {q(np.where(tot > 0, ec / np.where(tot > 0, tot, 1), np.nan))}')
    sin = S[(S.n_marcadores_ojos == 0)]['sub'].tolist()
    print('Registros sin marcadores de ojos:', sin)
    print('Primer marcador de ojos del registro:', S.primer_marcador_ojos.replace('', 'ninguno').value_counts().to_dict())
    print('Tiempo hasta el primer tren (s):', q(S.primer_tren_s.values))
    print('Trenes por frecuencia y registro:', {fr: S[f'n_trenes_{fr}Hz'].value_counts().sort_index().to_dict() for fr in FRECS})
    desconocido = B[(~B.marcador_previo) & (B.n_cambios_dentro == 0)]
    print('Trenes sin ningún marcador de ojos antes ni dentro (estado desconocido según el protocolo):', len(desconocido),
          'en', desconocido['sub'].nunique(), 'registros')
    print('Trenes sin cambio de ojos dentro:', int((B.n_cambios_dentro == 0).sum()), 'de', len(B))
    otras = sorted({x for v in S.frecuencias_tren for x in v.split()} - {f'{fr}Hz' for fr in FRECS})
    print('Otras frecuencias de tren:', {o: int(S.frecuencias_tren.str.split().apply(lambda v: o in v).sum()) for o in otras}, '(registros)')


if __name__ == '__main__':
    main()
