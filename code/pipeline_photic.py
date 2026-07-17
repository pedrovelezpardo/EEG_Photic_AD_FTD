"""
Pipeline photic ds006036 — ICA preprocessing, features, driving index, wPLI.

Reproduce el primer notebook (`EEG_Photic_AD_FTD_Pipeline.ipynb`) como
script standalone.

Uso:
    python pipeline_photic.py \
        --raw_dir /path/to/ds006036 \
        --participants_tsv participants.tsv \
        --output_dir results/

Produce:
    features_ica.csv   Per-subject feature matrix (DI, TAR, IAF, wPLI-ROIs)
    wpli_10Hz.csv      Per-subject wPLI @ 10 Hz per ROI pair

Requiere: mne 1.12.1, mne-connectivity, scipy, statsmodels, pandas, numpy
"""
import os
import time
import argparse
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import mne
from mne.preprocessing import ICA
from scipy.signal import welch
try:
    from mne_connectivity import spectral_connectivity_epochs
except Exception:
    spectral_connectivity_epochs = None

mne.set_log_level('ERROR')

PHOTIC_FREQS = [5, 10, 15, 20]
ROIS = {
    'post':  ['O1', 'O2', 'P3', 'P4', 'Pz', 'P7', 'P8'],
    'cent':  ['C3', 'C4', 'Cz'],
    'front': ['Fp1', 'Fp2', 'F3', 'F4', 'F7', 'F8', 'Fz'],
}
BANDS = {'delta': (1, 4), 'theta': (4, 8), 'alpha': (8, 13),
         'beta': (13, 30), 'gamma': (30, 45)}


def detect_block_end(ev_df, photic_onset, photic_freq):
    """End of a photic block: first gap > 3x expected inter-pulse interval."""
    expected = 1.0 / photic_freq
    pulses = ev_df[(ev_df['onset'] >= photic_onset) &
                    (ev_df['value'] == 'Photo/HV mark')].sort_values('onset')['onset'].values
    if len(pulses) < 3:
        return photic_onset + 20
    diffs = np.diff(pulses)
    big = np.where(diffs > 3 * expected)[0]
    return pulses[big[0]] if len(big) > 0 else pulses[-1]


def get_eye_state(t, ev_df):
    pr = ev_df[(ev_df['onset'] <= t) &
                (ev_df['value'].isin(['open eyes', 'closed eyes']))]
    return 'closed' if len(pr) == 0 else pr.iloc[-1]['value'].split()[0]


def segments(ev_df, freq_hz, eye_state, buf=0.5):
    photic = ev_df[ev_df['value'] == f'PHOTO {freq_hz}Hz'].sort_values('onset')
    segs = []
    for _, ev in photic.iterrows():
        bs = ev['onset'] + buf
        be = detect_block_end(ev_df, ev['onset'], freq_hz)
        eyes = ev_df[(ev_df['onset'] >= ev['onset']) &
                      (ev_df['onset'] <= be) &
                      (ev_df['value'].isin(['open eyes', 'closed eyes']))].sort_values('onset')
        cur = get_eye_state(ev['onset'], ev_df)
        cs = bs
        for _, eev in eyes.iterrows():
            new = eev['value'].split()[0]
            if cur == eye_state and eev['onset'] - cs > buf:
                segs.append((cs, eev['onset'] - buf / 2))
            cur = new
            cs = eev['onset'] + buf / 2
        if cur == eye_state and be - cs > buf:
            segs.append((cs, be))
    return segs


def cat_data(segs, data, sfreq):
    cs = [data[:, int(s * sfreq):int(e * sfreq)] for s, e in segs]
    return np.concatenate(cs, axis=1) if cs else None


def reject_epochs(d, thr=150e-6, nsec=2, sfreq=500):
    if d is None:
        return None, 0, 0
    n = int(nsec * sfreq)
    nep = d.shape[1] // n
    if nep == 0:
        return None, 0, 0
    keep = [i for i in range(nep)
            if np.all(np.ptp(d[:, i * n:(i + 1) * n], axis=1) < thr)]
    if not keep:
        return None, 0, nep
    return (np.concatenate([d[:, i * n:(i + 1) * n] for i in keep], axis=1),
            len(keep), nep)


def detect_bad_channels(raw, threshold=3.5):
    data = raw.get_data(picks=mne.pick_types(raw.info, eeg=True))
    rms = np.sqrt(np.mean(data ** 2, axis=1))
    med = np.median(rms); mad = np.median(np.abs(rms - med))
    if mad == 0:
        return []
    z = np.abs(rms - med) / mad / 1.4826
    ch_eeg = [raw.ch_names[i] for i in mne.pick_types(raw.info, eeg=True)]
    return [ch_eeg[i] for i in np.where(z > threshold)[0]]


def features_spectral(d_roi, sfreq, target=None):
    if d_roi is None or d_roi.shape[1] < int(2 * sfreq):
        return None
    freqs, p = welch(d_roi, fs=sfreq,
                     nperseg=min(int(2 * sfreq), d_roi.shape[1]), noverlap=0)
    pa = p.mean(axis=0)
    total = np.sum(pa[(freqs >= 1) & (freqs <= 45)])
    f = {}
    for bn, (lo, hi) in BANDS.items():
        b = np.sum(pa[(freqs >= lo) & (freqs <= hi)])
        f[f'P_{bn}'] = b
        f[f'Prel_{bn}'] = b / total if total > 0 else np.nan
    f['tar'] = f['P_theta'] / f['P_alpha'] if f['P_alpha'] > 0 else np.nan
    f['sfr'] = ((f['P_delta'] + f['P_theta']) / (f['P_alpha'] + f['P_beta'])
                if (f['P_alpha'] + f['P_beta']) > 0 else np.nan)
    ar = (freqs >= 7) & (freqs <= 13)
    if ar.sum() > 0:
        f['IAF'] = freqs[ar][np.argmax(pa[ar])]
    if target is not None:
        ip = np.argmin(np.abs(freqs - target))
        peak = pa[ip]
        m = ((freqs >= target - 2) & (freqs <= target + 2)) & (np.abs(freqs - target) > 0.5)
        if m.sum() > 0:
            f['di'] = peak / np.median(pa[m])
        for hn, fh in [(2, 2 * target), (3, 3 * target)]:
            if fh <= 40:
                ih = np.argmin(np.abs(freqs - fh))
                mh = ((freqs >= fh - 2) & (freqs <= fh + 2)) & (np.abs(freqs - fh) > 0.5)
                if mh.sum() > 0:
                    f[f'h{hn}'] = pa[ih] / np.median(pa[mh])
    return f


def preprocess_and_ica(raw, stim_freqs=(5, 10, 15, 20)):
    """Filters + notch + bad channel interpolation + ICA infomax extended,
    with protective rule for stim-locked components (SSVEPs)."""
    raw.filter(1.0, 45.0, fir_design='firwin', verbose=False)
    raw.notch_filter(freqs=[50], notch_widths=1, verbose=False)
    rn = {k: v for k, v in {'T3':'T7','T4':'T8','T5':'P7','T6':'P8'}.items()
          if k in raw.ch_names}
    if rn:
        raw.rename_channels(rn)
    raw.set_montage(mne.channels.make_standard_montage('standard_1020'),
                    on_missing='ignore', verbose=False)
    bads = detect_bad_channels(raw)
    n_bad = len(bads)
    if n_bad > 4:
        raise RuntimeError(f'too_many_bad:{n_bad}')
    if bads:
        raw.info['bads'] = bads
        raw.interpolate_bads(reset_bads=True, verbose=False)

    ica = ICA(n_components=15, method='infomax',
              fit_params=dict(extended=True),
              random_state=42, max_iter=200, verbose=False)
    ica.fit(raw)
    eog_inds, _ = ica.find_bads_eog(raw, ch_name=['Fp1', 'Fp2'],
                                     threshold=2.5, verbose=False)
    try:
        muscle_inds, _ = ica.find_bads_muscle(raw, threshold=0.5, verbose=False)
    except Exception:
        muscle_inds = []
    candidates = list(set(eog_inds + muscle_inds))
    # Protective rule for SSVEP components
    if candidates:
        sources = ica.get_sources(raw).get_data()
        sfreq_ica = raw.info['sfreq']
        safe = []
        for c in candidates:
            fc, pc = welch(sources[c], fs=sfreq_ica, nperseg=int(2 * sfreq_ica))
            band = (fc >= 1) & (fc <= 30)
            idx_max = np.argmax(pc[band]) + np.where(band)[0][0]
            peak_freq = fc[idx_max]
            if not any(abs(peak_freq - sf) < 1.5 for sf in stim_freqs):
                safe.append(c)
        ica.exclude = safe
    else:
        ica.exclude = []
    ica.apply(raw, verbose=False)
    return raw, n_bad, len(ica.exclude)


def wpli_for_photic_10Hz(raw, ev, sfreq, epoch_len_s=2.0):
    """wPLI matrix on the 10Hz photic segments, per ROI pair."""
    if spectral_connectivity_epochs is None:
        return None
    segs = segments(ev, 10, 'closed')
    if not segs:
        return None
    epoch_len = int(epoch_len_s * sfreq)
    ch_keep = [c for c in raw.ch_names if c in sum(ROIS.values(), [])]
    picks = mne.pick_channels(raw.ch_names, include=ch_keep)
    data = raw.get_data(picks=picks)
    all_data = []
    for s, e in segs:
        i0, i1 = int(s * sfreq), int(e * sfreq)
        nep = (i1 - i0) // epoch_len
        for k in range(nep):
            all_data.append(data[:, i0 + k * epoch_len:i0 + (k + 1) * epoch_len])
    if len(all_data) < 2:
        return None
    epochs_array = np.array(all_data)
    con = spectral_connectivity_epochs(
        epochs_array, method='wpli', sfreq=sfreq,
        fmin=9, fmax=11, faverage=True, verbose=False)
    con_data = con.get_data(output='dense').squeeze()

    ch_idx = {c: ch_keep.index(c) for c in ch_keep}
    roi_idx = {r: [ch_idx[c] for c in chs if c in ch_idx]
               for r, chs in ROIS.items()}
    out = {}
    for r1 in ['post', 'cent', 'front']:
        for r2 in ['post', 'cent', 'front']:
            idx1, idx2 = roi_idx[r1], roi_idx[r2]
            if r1 == r2:
                vals = [con_data[i, j] for i in idx1 for j in idx2 if i > j]
            else:
                vals = [con_data[i, j] for i in idx1 for j in idx2 if con_data[i, j] > 0]
                vals += [con_data[j, i] for i in idx1 for j in idx2 if con_data[j, i] > 0]
            out[f'wpli_10Hz_{r1}_{r2}'] = float(np.mean(vals)) if vals else np.nan
    return out


def process_subject(sub_key, meta_row, raw_dir):
    fp_set = os.path.join(raw_dir, sub_key, 'eeg',
                          f'{sub_key}_task-photomark_eeg.set')
    fp_ev = os.path.join(raw_dir, sub_key, 'eeg',
                         f'{sub_key}_task-photomark_events.tsv')
    if not (os.path.exists(fp_set) and os.path.exists(fp_ev)):
        return None, None, 'files_missing'
    raw = mne.io.read_raw_eeglab(fp_set, preload=True, verbose=False)
    raw, n_bad, n_ica_excl = preprocess_and_ica(raw)
    ev = pd.read_csv(fp_ev, sep='\t')
    ev['value'] = ev['value'].astype(str).str.strip()
    sfreq = raw.info['sfreq']

    out = {'sub_id': sub_key, 'group': meta_row['Group'],
           'sex': meta_row['Gender'], 'age': int(meta_row['Age']),
           'mmse': int(str(meta_row['MMSE']).strip()),
           'dur_s': float(raw.times[-1]),
           'n_bad_ch': n_bad, 'n_ica_excl': n_ica_excl}

    for fHz in PHOTIC_FREQS:
        segs = segments(ev, fHz, 'closed')
        total = sum(e - s for s, e in segs)
        out[f'secs_{fHz}Hz'] = total
        if total < 2:
            continue
        for roi_name, roi_ch in ROIS.items():
            picks = mne.pick_channels(raw.ch_names, include=roi_ch)
            if len(picks) == 0:
                continue
            d = raw.get_data(picks=picks)
            sd = cat_data(segs, d, sfreq)
            sd_clean, n_kept, _ = reject_epochs(sd, sfreq=sfreq)
            if sd_clean is None:
                continue
            out[f'{roi_name}_{fHz}Hz_nep'] = n_kept
            ft = features_spectral(sd_clean, sfreq, target=fHz)
            if ft:
                for k, v in ft.items():
                    out[f'{roi_name}_{fHz}Hz_{k}'] = v

    wpli = wpli_for_photic_10Hz(raw, ev, sfreq)
    wpli_out = {'sub_id': sub_key, 'group': meta_row['Group']}
    if wpli is not None:
        wpli_out.update(wpli)

    return out, wpli_out, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw_dir', required=True, help='ds006036 root directory')
    ap.add_argument('--participants_tsv', required=True)
    ap.add_argument('--output_dir', required=True)
    args = ap.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    participants = pd.read_csv(args.participants_tsv, sep='\t')
    participants.columns = [c.strip() for c in participants.columns]
    participants['Group'] = participants['Group'].str.strip()
    participants['Gender'] = participants['Gender'].str.strip()
    P = {r['participant_id']: r for _, r in participants.iterrows()}

    results, wpli_results, errors = [], [], []
    t0 = time.time()
    for i in range(1, 89):
        sub_key = f'sub-{i:03d}'
        if sub_key not in P:
            continue
        try:
            out, wpli_out, err = process_subject(sub_key, P[sub_key], args.raw_dir)
            if err:
                errors.append((sub_key, err))
                continue
            results.append(out)
            if wpli_out is not None:
                wpli_results.append(wpli_out)
        except Exception as e:
            errors.append((sub_key, str(e)[:60]))
        if i % 10 == 0:
            print(f'  {i}/88 | {time.time()-t0:.1f}s')

    pd.DataFrame(results).to_csv(
        os.path.join(args.output_dir, 'features_ica.csv'), index=False)
    pd.DataFrame(wpli_results).to_csv(
        os.path.join(args.output_dir, 'wpli_10Hz.csv'), index=False)
    print(f'\nOK: {len(results)} subjects, {len(errors)} errors')


if __name__ == '__main__':
    main()
