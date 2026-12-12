"""Reetiquetado de ds006036 entre las versiones 1.0.7 y 1.1.0 de OpenNeuro (10-12-2026).

La versión 1.1.0 (12-11-2026) anuncia «Fixes on filenames». Este script compara las dos versiones por el
contenido de cada archivo (la clave SHA-256 de git-annex que OpenNeuro publica como id de cada archivo) y
responde cuatro preguntas.
  1. ¿Qué registro de la 1.0.7 lleva cada identificador en la 1.1.0?
  2. ¿Algún registro cambió de grupo diagnóstico, de sexo o de edad al cambiar de identificador?
  3. ¿Con qué etiquetado se hizo el análisis original del proyecto? Se responde con la duración de cada registro.
  4. ¿Qué etiquetado une cada registro fótico con el registro de reposo de la misma persona en ds004504?
     Se responde con la huella espectral (potencia relativa por bandas, cociente theta/alfa y frecuencia alfa
     individual), que en una misma persona se parece entre dos registros con ojos cerrados.

Lee solo metadatos públicos (CC0) y las tablas de características del análisis original (relabeling/inputs_v1/,
calculadas con los nombres de archivo de la versión 1.0.7); no lee EEG crudo.
Uso, desde la raíz del repositorio:
    python relabeling/02_reetiquetado_ds006036.py
"""
import io
import json
import os

import numpy as np
import pandas as pd
import requests

AQUI = 'relabeling'
CACHE = 'openneuro_listings'
NCH, FS = 19, 500          # canales (channels.tsv) y frecuencia de muestreo (eeg.json) de ds006036
N_PERM = 2000
rng = np.random.default_rng(20261210)


def listado(ds, tag):
    ruta = os.path.join(CACHE, f'{ds}_{tag}.json')
    if os.path.exists(ruta):
        return json.load(open(ruta))
    q = ('query($ds: ID!, $tag: String!){ snapshot(datasetId: $ds, tag: $tag){ '
         'files(recursive: true){ id filename size directory urls } } }')
    r = requests.post('https://openneuro.org/crn/graphql', json={'query': q, 'variables': {'ds': ds, 'tag': tag}},
                      timeout=180)
    r.raise_for_status()
    fs = [f for f in r.json()['data']['snapshot']['files'] if not f['directory']]
    os.makedirs(CACHE, exist_ok=True)
    json.dump(fs, open(ruta, 'w'))
    return fs


def por_sujeto(fs, sufijo):
    return {f['filename'].split('/')[0]: f for f in fs
            if f['filename'].startswith('sub-') and f['filename'].endswith(sufijo)}


def participantes(fs):
    f = next(f for f in fs if f['filename'] == 'participants.tsv')
    p = pd.read_csv(io.BytesIO(requests.get(f['urls'][0], timeout=60).content), sep='\t', encoding='utf-8-sig')
    p.columns = [c.replace('\xa0', '').strip() for c in p.columns]
    for c in p.columns:
        if p[c].dtype == object:
            p[c] = p[c].astype(str).str.strip()
    return p.set_index('participant_id')


# 1. Mapa por contenido -------------------------------------------------------------------------------
v7, v11 = listado('ds006036', '1.0.7'), listado('ds006036', '1.1.0')
p7, p11 = participantes(v7), participantes(v11)
print('participants.tsv idéntico en 1.0.7 y 1.1.0:', p7.equals(p11))
f7, f11 = por_sujeto(v7, '_eeg.fdt'), por_sujeto(v11, '_eeg.fdt')
e7, e11 = por_sujeto(v7, '_events.tsv'), por_sujeto(v11, '_events.tsv')
s7, s11 = por_sujeto(v7, '_eeg.set'), por_sujeto(v11, '_eeg.set')
dur7 = {s: f7[s]['size'] / (4 * NCH * FS) for s in f7}
clave7 = {f['id']: s for s, f in f7.items()}
m = pd.DataFrame([dict(id_v1_1_0=s, id_v1_0_7=clave7.get(f11[s]['id']), bytes_fdt=f11[s]['size'],
                       dur_s=round(f11[s]['size'] / (4 * NCH * FS), 2)) for s in sorted(f11)])
m['metodo'] = np.where(m.id_v1_0_7.notna(), 'misma clave git-annex del .fdt', 'contenido nuevo en la 1.1.0, sin par en la 1.0.7')
par = m.id_v1_0_7.notna()
quitados = sorted(set(f7) - set(m.id_v1_0_7.dropna()))
m['events_misma_clave'] = [bool(b) and e11[a]['id'] == e7[b]['id'] for a, b in zip(m.id_v1_1_0, m.id_v1_0_7.fillna(''))]
m['set_misma_clave'] = [bool(b) and s11[a]['id'] == s7[b]['id'] for a, b in zip(m.id_v1_1_0, m.id_v1_0_7.fillna(''))]
print(f'\n1. Registros de la 1.1.0 hallados en la 1.0.7 por la clave del .fdt: {int(par.sum())} de {len(m)}')
print('   Contenido nuevo en la 1.1.0 (sin par en la 1.0.7):',
      ', '.join(f'{s} ({d:.1f} s)' for s, d in zip(m.id_v1_1_0[~par], m.dur_s[~par])))
print('   Contenido de la 1.0.7 que ya no está en la 1.1.0:', ', '.join(f'{s} ({dur7[s]:.1f} s)' for s in quitados))
print('   ¿Cada registro de la 1.0.7 aparece una sola vez? ', m.id_v1_0_7.dropna().is_unique)
print('   events.tsv con la misma clave que el de su registro en la 1.0.7:', int(m.events_misma_clave.sum()), 'de', int(par.sum()),
      '| eeg.set con la misma clave:', int(m.set_misma_clave.sum()))

# 2. ¿Qué cambia para cada registro? ------------------------------------------------------------------
for c, col in [('grupo', 'Group'), ('sexo', 'Gender'), ('edad', 'Age'), ('mmse', 'MMSE')]:
    m[f'{c}_id_1_1_0'] = m.id_v1_1_0.map(p11[col])
    m[f'{c}_id_1_0_7'] = m.id_v1_0_7.map(p11[col])
mov = m[par & (m.id_v1_1_0 != m.id_v1_0_7)]
edad_dif = (pd.to_numeric(mov.edad_id_1_1_0) - pd.to_numeric(mov.edad_id_1_0_7)).abs()
mmse_dif = (pd.to_numeric(mov.mmse_id_1_1_0, errors='coerce') - pd.to_numeric(mov.mmse_id_1_0_7, errors='coerce')).abs()
print(f'\n2. Registros hallados en ambas versiones que cambian de identificador: {len(mov)} de {int(par.sum())}')
print('   cambian de grupo:', int((mov.grupo_id_1_1_0 != mov.grupo_id_1_0_7).sum()),
      '| cambian de sexo:', int((mov.sexo_id_1_1_0 != mov.sexo_id_1_0_7).sum()),
      f'| diferencia de edad: mediana {edad_dif.median():.0f} años, máxima {edad_dif.max():.0f}',
      f'| diferencia de MMSE: mediana {mmse_dif.median():.0f}, máxima {mmse_dif.max():.0f}')
print(pd.crosstab(mov.grupo_id_1_0_7, mov.grupo_id_1_1_0, rownames=['grupo según id 1.0.7'],
                  colnames=['grupo según id 1.1.0']).to_string())

# 3. ¿Qué etiquetado usó el análisis original? ------------------------------------------------------
ica = pd.read_csv(os.path.join(AQUI, 'inputs_v1', 'features_ica.csv')).set_index('sub_id')
d = pd.DataFrame({'proyecto': ica.dur_s, 'v1_0_7': pd.Series(dur7), 'v1_1_0': m.set_index('id_v1_1_0').dur_s}).dropna()
print('\n3. Duración de cada registro en features_ica.csv frente a cada versión (|diferencia| < 0,05 s):')
for v in ['v1_0_7', 'v1_1_0']:
    print(f'   {v}: coinciden {int(((d[v] - d.proyecto).abs() < 0.05).sum())} de {len(d)}')

# 4. Huella espectral fótico-reposo -----------------------------------------------------------------
rest = pd.read_csv(os.path.join(AQUI, 'inputs_v1', 'features_resting.csv')).set_index('sub_id')
grupo_rest = rest.group
medidas = ['Prel_delta', 'Prel_theta', 'Prel_alpha', 'Prel_beta', 'Prel_gamma', 'tar', 'IAF']
bloques = [5, 10, 15, 20]
fot = pd.DataFrame(index=ica.index)
for roi in ['post', 'cent', 'front']:
    for med in medidas:
        cols = [f'{roi}_{f}Hz_{med}' for f in bloques if f'{roi}_{f}Hz_{med}' in ica.columns]
        fot[f'{roi}_{med}'] = ica[cols].median(axis=1)
rep = pd.DataFrame({c: rest[f'rest_{c}'] for c in fot.columns if f'rest_{c}' in rest.columns})
fot = fot[rep.columns]
nuevo_de_viejo = dict(zip(m.id_v1_0_7[par], m.id_v1_1_0[par]))   # los 3 contenidos nuevos no tienen par
etiquetados = {'1.0.7 (análisis original)': {s: s for s in fot.index},
               '1.1.0 (corregido)': {s: nuevo_de_viejo.get(s) for s in fot.index}}


def rangos_en_grupo(x, g):
    return x.groupby(g).rank(pct=True) - x.groupby(g).rank(pct=True).groupby(g).transform('mean')


def correlaciones(pareja):
    """Correlación de rangos dentro de grupo entre el registro fótico y el de reposo que le asigna cada etiquetado."""
    filas = [(s, pareja[s]) for s in fot.index if pareja.get(s) in rep.index]
    a = fot.loc[[x for x, _ in filas]].reset_index(drop=True)
    b = rep.loc[[y for _, y in filas]].reset_index(drop=True)
    g = grupo_rest.loc[[y for _, y in filas]].reset_index(drop=True)
    out = {}
    for c in rep.columns:
        ok = a[c].notna() & b[c].notna()
        out[c] = np.corrcoef(rangos_en_grupo(a[c][ok], g[ok]), rangos_en_grupo(b[c][ok], g[ok]))[0, 1]
    return pd.Series(out), len(filas)


tabla = {}
for nombre, pareja in etiquetados.items():
    r, n = correlaciones(pareja)
    tabla[f'{nombre}, n={n}'] = r
tabla = pd.DataFrame(tabla)
print('\n4a. Correlación de rangos dentro de grupo entre el registro fótico (ojos cerrados, mediana de los cuatro')
print('    bloques) y el registro de reposo de ds004504 que cada etiquetado le asigna:')
print(tabla.round(2).to_string())
print('    media de las', len(tabla), 'medidas:', tabla.mean().round(3).to_dict())

# Nulo: permutaciones al azar dentro de grupo de las parejas del etiquetado 1.1.0
base = etiquetados['1.1.0 (corregido)']
validos = [s for s in fot.index if base.get(s) in rep.index]
g_val = pd.Series({s: grupo_rest[base[s]] for s in validos})
nulo = []
for _ in range(N_PERM):
    perm = {}
    for g, idx in g_val.groupby(g_val).groups.items():
        destinos = [base[s] for s in idx]
        for s, t in zip(idx, rng.permutation(destinos)):
            perm[s] = t
    nulo.append(correlaciones(perm)[0].mean())
nulo = np.array(nulo)
for nombre in tabla.columns:
    obs = tabla[nombre].mean()
    print(f'    {nombre}: media {obs:.3f}; percentil en {N_PERM} emparejamientos al azar dentro de grupo '
          f'{(nulo < obs).mean() * 100:.1f} (nulo: media {nulo.mean():.3f}, P2,5-P97,5 {np.percentile(nulo, 2.5):.3f} a {np.percentile(nulo, 97.5):.3f})')

# Identificación: ¿el registro de reposo más parecido es el que asigna el etiquetado?
z_f = fot.groupby(grupo_rest.reindex(fot.index).fillna(ica.group)).transform(lambda x: (x - x.mean()) / x.std())
z_r = rep.groupby(grupo_rest).transform(lambda x: (x - x.mean()) / x.std())
print('\n4b. Identificación dentro de grupo con las', len(rep.columns), 'medidas (correlación entre perfiles):')
for nombre, pareja in etiquetados.items():
    aciertos, rangos, azar = 0, [], []
    for s in fot.index:
        t = pareja.get(s)
        if t not in rep.index:
            continue
        cand = grupo_rest.index[grupo_rest == grupo_rest[t]]
        x = z_f.loc[s]
        cors = {c: x.corr(z_r.loc[c]) for c in cand}
        orden = sorted(cors, key=cors.get, reverse=True)
        rangos.append(orden.index(t) + 1)
        azar.append(1 / len(cand))
        aciertos += orden[0] == t
    print(f'    {nombre}: aciertos {aciertos} de {len(rangos)} (al azar se esperarían {sum(azar):.1f}); '
          f'rango mediano de la pareja asignada {np.median(rangos):.0f}')

m.to_csv(os.path.join(AQUI, 'mapa_ds006036_v1.0.7_a_v1.1.0.csv'), index=False)
print('\nMapa guardado en', os.path.join(AQUI, 'mapa_ds006036_v1.0.7_a_v1.1.0.csv'))
