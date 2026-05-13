"""Pipeline minimal sobre sujetos válidos."""
import os, sys, time, warnings, json
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import mne
from scipy.signal import welch
mne.set_log_level('ERROR')

DATA_DIR = "/tmp/all_data"
OUT_DIR = "/tmp/features"
os.makedirs(OUT_DIR, exist_ok=True)

PHOTIC_FREQS = [5, 10, 15, 20]
ROIS = {
    'post': ['O1','O2','P3','P4','Pz','T5','T6'],
    'cent': ['C3','C4','Cz'],
    'front': ['Fp1','Fp2','F3','F4','F7','F8','Fz'],
}
BANDS = {'delta':(1,4),'theta':(4,8),'alpha':(8,13),'beta':(13,30)}

participants = pd.read_csv("https://raw.githubusercontent.com/OpenNeuroDatasets/ds006036/main/participants.tsv",sep='\t')
participants.columns=[c.strip() for c in participants.columns]
participants['Group']=participants['Group'].str.strip()
participants['Gender']=participants['Gender'].str.strip()
P_DICT = {r['participant_id']: r for _,r in participants.iterrows()}

valid = json.load(open('/tmp/sub_status.json'))['good']

def detect_block_end(ev_df, photic_onset, photic_freq):
    expected = 1.0/photic_freq
    pulses = ev_df[(ev_df['onset']>=photic_onset)&(ev_df['value']=='Photo/HV mark')].sort_values('onset')['onset'].values
    if len(pulses)<3: return photic_onset+20
    diffs = np.diff(pulses)
    big = np.where(diffs > 3*expected)[0]
    return pulses[big[0]] if len(big)>0 else pulses[-1]

def get_eye_state(t, ev_df):
    pr = ev_df[(ev_df['onset']<=t)&(ev_df['value'].isin(['open eyes','closed eyes']))]
    return 'closed' if len(pr)==0 else pr.iloc[-1]['value'].split()[0]

def segments(ev_df, freq_hz, eye_state, buf=0.5):
    photic = ev_df[ev_df['value']==f'PHOTO {freq_hz}Hz'].sort_values('onset')
    segs = []
    for _,ev in photic.iterrows():
        bs = ev['onset']+buf
        be = detect_block_end(ev_df, ev['onset'], freq_hz)
        eyes = ev_df[(ev_df['onset']>=ev['onset'])&(ev_df['onset']<=be)&
                     (ev_df['value'].isin(['open eyes','closed eyes']))].sort_values('onset')
        cur = get_eye_state(ev['onset'], ev_df); cs=bs
        for _,eev in eyes.iterrows():
            new = eev['value'].split()[0]
            if cur==eye_state and eev['onset']-cs>buf: segs.append((cs, eev['onset']-buf/2))
            cur, cs = new, eev['onset']+buf/2
        if cur==eye_state and be-cs>buf: segs.append((cs, be))
    return segs

def cat_data(segs, data, sfreq):
    cs = [data[:, int(s*sfreq):int(e*sfreq)] for s,e in segs]
    return np.concatenate(cs, axis=1) if cs else None

def reject(d, thr=150e-6, nsec=2, sfreq=500):
    if d is None: return None
    n = int(nsec*sfreq); nep = d.shape[1]//n
    if nep==0: return None
    keep = [i for i in range(nep) if np.all(np.ptp(d[:,i*n:(i+1)*n],axis=1)<thr)]
    if not keep: return None
    return np.concatenate([d[:,i*n:(i+1)*n] for i in keep], axis=1), len(keep), nep

def features(d_roi, sfreq, target=None):
    if d_roi is None or d_roi.shape[1]<int(2*sfreq): return None
    freqs, p = welch(d_roi, fs=sfreq, nperseg=min(int(2*sfreq), d_roi.shape[1]), noverlap=0)
    pa = p.mean(axis=0)
    total = np.sum(pa[(freqs>=1)&(freqs<=45)])
    f = {}
    for bn,(lo,hi) in BANDS.items():
        b = np.sum(pa[(freqs>=lo)&(freqs<=hi)])
        f[f'P_{bn}'] = b
        f[f'Prel_{bn}'] = b/total if total>0 else np.nan
    f['tar'] = f['P_theta']/f['P_alpha'] if f['P_alpha']>0 else np.nan
    f['sfr'] = (f['P_delta']+f['P_theta'])/(f['P_alpha']+f['P_beta']) if (f['P_alpha']+f['P_beta'])>0 else np.nan
    if target is not None:
        ip = np.argmin(np.abs(freqs-target)); peak = pa[ip]
        m = ((freqs>=target-2)&(freqs<=target+2))&(np.abs(freqs-target)>0.5)
        if m.sum()>0:
            f[f'di'] = peak/np.median(pa[m])
        for hn, fh in [(2,2*target), (3,3*target)]:
            if fh<=40:
                ih=np.argmin(np.abs(freqs-fh))
                mh=((freqs>=fh-2)&(freqs<=fh+2))&(np.abs(freqs-fh)>0.5)
                if mh.sum()>0: f[f'h{hn}']=pa[ih]/np.median(pa[mh])
    return f

results = []
t0 = time.time()
errors = []
for sub_key in valid:
    if sub_key not in P_DICT: continue
    row = P_DICT[sub_key]
    fp_set = f"{DATA_DIR}/{sub_key}_task-photomark_eeg.set"
    fp_ev = f"{DATA_DIR}/{sub_key}_task-photomark_events.tsv"
    if not (os.path.exists(fp_set) and os.path.exists(fp_ev)):
        errors.append((sub_key, 'files_missing')); continue
    try:
        raw = mne.io.read_raw_eeglab(fp_set, preload=True, verbose=False)
        raw.filter(1.0, 45.0, fir_design='firwin', verbose=False)
        raw.notch_filter(freqs=[50], notch_widths=1, verbose=False)
    except Exception as e:
        errors.append((sub_key, f'load:{str(e)[:50]}')); continue
    ev = pd.read_csv(fp_ev, sep='\t'); ev['value']=ev['value'].astype(str).str.strip()
    sfreq = raw.info['sfreq']
    out = {'sub_id':sub_key,'group':row['Group'],'sex':row['Gender'],
           'age':int(row['Age']),'mmse':int(str(row['MMSE']).strip()),
           'dur_s':float(raw.times[-1])}
    for fHz in PHOTIC_FREQS:
        segs = segments(ev, fHz, 'closed')
        total = sum(e-s for s,e in segs)
        out[f'secs_{fHz}Hz'] = total
        if total<2: continue
        for roi_name, roi_ch in ROIS.items():
            picks = mne.pick_channels(raw.ch_names, include=roi_ch)
            if len(picks)==0: continue
            d = raw.get_data(picks=picks)
            sd = cat_data(segs, d, sfreq)
            rej = reject(sd, sfreq=sfreq)
            if rej is None: continue
            sd_clean, n_kept, n_orig = rej
            out[f'{roi_name}_{fHz}Hz_nep'] = n_kept
            ft = features(sd_clean, sfreq, target=fHz)
            if ft:
                for k,v in ft.items():
                    out[f'{roi_name}_{fHz}Hz_{k}'] = v
    results.append(out)
    if len(results)%5==0:
        print(f"  procesados {len(results)}/{len(valid)} | {time.time()-t0:.1f}s")

print(f"\nFin: {len(results)} sujetos procesados, {len(errors)} errores")
for sub,err in errors[:10]: print(f"  {sub}: {err}")
df = pd.DataFrame(results)
df.to_csv(f'{OUT_DIR}/features_valid.csv', index=False)
print(f"\nGuardado: {OUT_DIR}/features_valid.csv")
print(f"Distribución por grupo: {df['group'].value_counts().to_dict()}")
