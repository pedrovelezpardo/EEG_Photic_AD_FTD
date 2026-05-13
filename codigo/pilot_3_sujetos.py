"""
Análisis espectral CORREGIDO: limitamos cada bloque fótico a su duración real
detectando dónde paran los pulsos Photo/HV mark (cada bloque dura típicamente 18-22s).
"""
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import mne
from scipy.signal import welch
mne.set_log_level('ERROR')

DATA_DIR = "/tmp/pilot_data"
OUT_DIR = "/sessions/focused-nifty-thompson/mnt/Artículos Adicionales/EEG_Photic_AD_FTD/figuras"

subjects = [
    {"id":"001","group":"AD","color":"#d62728","age":57,"mmse":16},
    {"id":"037","group":"CN","color":"#2ca02c","age":57,"mmse":30},
    {"id":"066","group":"FTD","color":"#1f77b4","age":73,"mmse":20},
]
PHOTIC_STATES = ['PHOTO 5Hz','PHOTO 10Hz','PHOTO 15Hz','PHOTO 20Hz']
ROI_POSTERIOR = ['O1','O2','P3','P4','Pz']

def detect_block_end(ev_df, photic_onset, photic_freq):
    """
    Detectar el FIN real del bloque buscando cuándo paran los pulsos Photo/HV mark
    (que ocurren cada 1/photic_freq segundos durante la estimulación).
    """
    # Esperamos pulsos espaciados ~1/f s
    expected_gap = 1.0 / photic_freq
    # Tomar todos los Photo/HV mark después del photic_onset
    pulses = ev_df[(ev_df['onset'] >= photic_onset) & 
                   (ev_df['value']=='Photo/HV mark')].sort_values('onset')['onset'].values
    if len(pulses) < 3:
        return photic_onset + 20  # fallback: 20s típico
    # Buscar el primer "gap" significativo (> 3x el esperado) = fin de estimulación
    diffs = np.diff(pulses)
    big_gap_idx = np.where(diffs > 3*expected_gap)[0]
    if len(big_gap_idx) > 0:
        return pulses[big_gap_idx[0]]  # el pulso justo antes del gap
    return pulses[-1]  # último pulso si no hay gap

def get_eye_state_at(t, ev_df):
    prior = ev_df[(ev_df['onset'] <= t) & (ev_df['value'].isin(['open eyes','closed eyes']))]
    return 'closed' if len(prior)==0 else prior.iloc[-1]['value'].split()[0]

def get_segments(raw, ev_df, photic_state, eye_state, buffer=0.5):
    """Extrae segmentos de un bloque fótico específico filtrados por estado ocular."""
    freq_hz = int(photic_state.split()[1].rstrip('Hz'))
    photic_events = ev_df[ev_df['value']==photic_state].sort_values('onset')
    segments = []
    for _, ev in photic_events.iterrows():
        block_start = ev['onset'] + buffer
        block_end = detect_block_end(ev_df, ev['onset'], freq_hz)
        # Eventos oculares dentro del bloque
        eye_evs = ev_df[(ev_df['onset'] >= ev['onset']) & (ev_df['onset'] <= block_end) &
                        (ev_df['value'].isin(['open eyes','closed eyes']))].sort_values('onset')
        cur_state = get_eye_state_at(ev['onset'], ev_df)
        cur_start = block_start
        for _, eev in eye_evs.iterrows():
            new_state = eev['value'].split()[0]
            if cur_state == eye_state and eev['onset'] - cur_start > buffer:
                segments.append((cur_start, eev['onset'] - buffer/2))
            cur_state = new_state
            cur_start = eev['onset'] + buffer/2
        if cur_state == eye_state and block_end - cur_start > buffer:
            segments.append((cur_start, block_end))
    return segments

def segs_to_data(segs, data, sfreq):
    chunks = [data[:, int(st*sfreq):int(e*sfreq)] for st,e in segs]
    return np.concatenate(chunks, axis=1) if chunks else None

def psd(d, sfreq, nperseg_s=2):
    if d is None or d.shape[1] < int(nperseg_s*sfreq): return None, None
    nperseg = min(int(nperseg_s*sfreq), d.shape[1])
    freqs, p = welch(d, fs=sfreq, nperseg=nperseg, noverlap=0)
    return freqs, p.mean(axis=0)

def driving_index(freqs, psd_arr, f_stim, bw=2.0, exclude=0.5):
    idx_peak = np.argmin(np.abs(freqs - f_stim))
    peak = psd_arr[idx_peak]
    mask = ((freqs >= f_stim-bw) & (freqs <= f_stim+bw)) & (np.abs(freqs - f_stim) > exclude)
    return peak / np.median(psd_arr[mask])

# === Procesar todos los sujetos ===
print("="*70)
print("EXTRACCIÓN CORREGIDA")
print("="*70)

all_results = {}
for s in subjects:
    raw = mne.io.read_raw_eeglab(f"{DATA_DIR}/sub-{s['id']}_task-photomark_eeg.set",
                                  preload=True, verbose=False)
    raw.filter(1.0, 45.0, fir_design='firwin', verbose=False)
    raw.notch_filter(freqs=[50], notch_widths=1, verbose=False)
    ev_df = pd.read_csv(f"{DATA_DIR}/sub-{s['id']}_task-photomark_events.tsv", sep='\t')
    ev_df['value'] = ev_df['value'].astype(str).str.strip()
    picks = mne.pick_channels(raw.ch_names, include=ROI_POSTERIOR)
    data = raw.get_data(picks=picks)
    sfreq = raw.info['sfreq']
    
    print(f"\nsub-{s['id']} ({s['group']}):")
    sub_results = {}
    for fHz in [5, 10, 15, 20]:
        segs = get_segments(raw, ev_df, f'PHOTO {fHz}Hz', 'closed')
        total = sum(e-st for st,e in segs)
        sub_data = segs_to_data(segs, data, sfreq)
        freqs, p = psd(sub_data, sfreq)
        sub_results[fHz] = {'freqs': freqs, 'psd': p, 'secs': total, 'n_segs': len(segs)}
        # Mostrar los segmentos individuales para verificar
        seg_str = ", ".join(f"[{st:.1f}-{e:.1f}]" for st,e in segs[:5])
        if len(segs) > 5: seg_str += f", ... +{len(segs)-5} más"
        print(f"  PHOTO {fHz}Hz: {len(segs)} segs = {total:.2f}s | {seg_str}")
    all_results[s['id']] = {'meta': s, 'data': sub_results}

# === Figura 2 corregida: PSD por frecuencia, por sujeto ===
fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=False)
freq_colors = {5:'#fdae61', 10:'#d73027', 15:'#4575b4', 20:'#1a9850'}

for ax, s in zip(axes, subjects):
    r = all_results[s['id']]['data']
    for fHz in [5, 10, 15, 20]:
        if r[fHz]['psd'] is None: continue
        freqs = r[fHz]['freqs']
        mask = (freqs >= 2) & (freqs <= 30)
        ax.plot(freqs[mask], 10*np.log10(r[fHz]['psd'][mask]*1e12),
                color=freq_colors[fHz], lw=1.8, alpha=0.9,
                label=f"PHOTO {fHz}Hz ({r[fHz]['secs']:.1f}s)")
        ax.axvline(fHz, color=freq_colors[fHz], linestyle=':', lw=1, alpha=0.5)
    ax.set_title(f"sub-{s['id']}  |  {s['group']}  |  {s['age']} años, MMSE {s['mmse']}",
                 fontweight='bold', color=s['color'], fontsize=12)
    ax.set_xlabel("Frecuencia (Hz)")
    if ax==axes[0]: ax.set_ylabel("Potencia espectral (dB)")
    ax.legend(fontsize=8, loc='upper right')
    ax.grid(alpha=0.3)
    ax.set_xlim(2, 30)
plt.suptitle("Espectro durante cada bloque fótico (canales posteriores, ojos cerrados)\n"
             "Líneas verticales = frecuencia de estímulo. Un pico ahí = el cerebro respondió.",
             fontsize=11, y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/fig02_psd_por_frecuencia.png", dpi=150, bbox_inches='tight')
plt.close()

# === Driving Index recalculado ===
print("\n" + "="*70)
print("DRIVING INDEX recalculado (con bloques bien delimitados)")
print("="*70)
print(f"\n{'Sujeto':<10}{'Grupo':<8}{'5 Hz':>10}{'10 Hz':>10}{'15 Hz':>10}{'20 Hz':>10}")
print("-"*58)
driving_data = []
for s in subjects:
    r = all_results[s['id']]['data']
    row = {'sub_id': s['id'], 'group': s['group']}
    line = f"sub-{s['id']:<5}{s['group']:<8}"
    for fHz in [5, 10, 15, 20]:
        if r[fHz]['psd'] is None or r[fHz]['secs'] < 3:
            row[f'di_{fHz}Hz'] = np.nan
            line += f"{'-':>10}"
        else:
            di = driving_index(r[fHz]['freqs'], r[fHz]['psd'], fHz)
            row[f'di_{fHz}Hz'] = di
            line += f"{di:>10.2f}"
    driving_data.append(row)
    print(line)

# === Figura 3 corregida ===
fig, ax = plt.subplots(figsize=(11, 6))
freqs_list = [5, 10, 15, 20]
x = np.arange(len(freqs_list))
width = 0.25
colors = {'AD':'#d62728','CN':'#2ca02c','FTD':'#1f77b4'}
for i, s in enumerate(subjects):
    r = driving_data[i]
    values = [r[f'di_{f}Hz'] for f in freqs_list]
    bars = ax.bar(x + (i-1)*width, values, width, color=colors[s['group']],
                   label=f"sub-{s['id']} ({s['group']})", edgecolor='black', lw=0.5)
    for bar, v in zip(bars, values):
        if not np.isnan(v):
            ax.text(bar.get_x()+bar.get_width()/2, v+0.05, f"{v:.1f}",
                    ha='center', va='bottom', fontsize=9)
ax.axhline(1.0, color='gray', lw=1, linestyle='--')
ax.text(3.3, 1.05, 'driving_idx = 1\n(sin respuesta)', fontsize=8, color='gray')
ax.set_xticks(x)
ax.set_xticklabels([f"PHOTO {f} Hz" for f in freqs_list])
ax.set_ylabel("Driving Index (potencia f_estímulo / mediana vecindad)", fontsize=10)
ax.set_title("Respuesta al destello por sujeto y frecuencia (canales O1, O2, P3, P4, Pz)",
             fontweight='bold')
ax.legend()
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/fig03_driving_index_por_frecuencia.png", dpi=150, bbox_inches='tight')
plt.close()

# === Figura 4: zoom espectral por sujeto y frecuencia ===
fig, axes = plt.subplots(3, 4, figsize=(16, 9))
for col, fHz in enumerate([5, 10, 15, 20]):
    for row, s in enumerate(subjects):
        ax = axes[row, col]
        r = all_results[s['id']]['data'][fHz]
        if r['psd'] is None:
            ax.text(0.5,0.5,"sin datos", transform=ax.transAxes, ha='center', va='center')
            ax.set_xticks([]); ax.set_yticks([]); continue
        freqs = r['freqs']
        mask = (freqs >= fHz-4) & (freqs <= fHz+4)
        ax.plot(freqs[mask], 10*np.log10(r['psd'][mask]*1e12), color=s['color'], lw=2.2)
        ax.fill_between(freqs[mask], 
                         np.min(10*np.log10(r['psd'][mask]*1e12)),
                         10*np.log10(r['psd'][mask]*1e12),
                         color=s['color'], alpha=0.18)
        ax.axvline(fHz, color='red', linestyle=':', lw=1.5, alpha=0.7)
        if row == 0: ax.set_title(f"PHOTO {fHz} Hz", fontweight='bold', fontsize=11)
        if col == 0: ax.set_ylabel(f"sub-{s['id']} ({s['group']})\nPSD (dB)", color=s['color'])
        if row == 2: ax.set_xlabel("Frecuencia (Hz)")
        ax.grid(alpha=0.3)
        di = driving_index(freqs, r['psd'], fHz)
        ax.text(0.02, 0.96, f"DI = {di:.2f}\n({r['secs']:.1f}s)", transform=ax.transAxes,
                va='top', ha='left', fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.85))
plt.suptitle("Zoom espectral ±4 Hz alrededor de cada frecuencia de estímulo\n"
             "Línea roja = frecuencia del destello. DI = driving index. Buscamos un pico justo en la línea roja.",
             fontsize=11, y=1.00)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/fig04_zoom_espectro.png", dpi=150, bbox_inches='tight')
plt.close()

print(f"\nFiguras guardadas en:\n  {OUT_DIR}")
pd.DataFrame(driving_data).to_csv(f"{OUT_DIR}/pilot_driving_index.csv", index=False)
print("FIN")
