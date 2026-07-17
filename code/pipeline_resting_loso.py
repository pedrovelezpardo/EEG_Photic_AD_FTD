"""
Pipeline resting-state ds004504 + LOSO cross-validation.

Este script reproduce el segundo notebook (`EEG_Resting_LOSO_Pipeline.ipynb`),
convertido a script standalone (sin Colab dependencies).

Uso:
    python pipeline_resting_loso.py \
        --raw_dir /path/to/ds004504 \
        --photic_features features_ica.csv \
        --output_dir results/

Requiere: mne 1.12.1, mne-connectivity, scikit-learn 1.7.2, xgboost, statsmodels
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
from scipy.stats import binomtest

from sklearn.model_selection import LeaveOneOut
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score, confusion_matrix
import xgboost as xgb

mne.set_log_level('ERROR')

# ============================================================
# Constants
# ============================================================
ROIS = {
    'post':  ['O1','O2','P3','P4','Pz','P7','P8'],
    'cent':  ['C3','C4','Cz'],
    'front': ['Fp1','Fp2','F3','F4','F7','F8','Fz'],
}
BANDS = {'delta':(1,4),'theta':(4,8),'alpha':(8,13),'beta':(13,30),'gamma':(30,45)}


# ============================================================
# Preprocessing utils
# ============================================================
def detect_bad_channels(raw, threshold=3.5):
    data = raw.get_data(picks=mne.pick_types(raw.info, eeg=True))
    rms = np.sqrt(np.mean(data ** 2, axis=1))
    med = np.median(rms); mad = np.median(np.abs(rms - med))
    if mad == 0:
        return []
    z = np.abs(rms - med) / mad / 1.4826
    ch_eeg = [raw.ch_names[i] for i in mne.pick_types(raw.info, eeg=True)]
    return [ch_eeg[i] for i in np.where(z > threshold)[0]]


def reject_epochs_2s(data, thr=150e-6, sfreq=500):
    n = int(2 * sfreq)
    nep = data.shape[1] // n
    if nep == 0:
        return None, 0, 0
    keep = [i for i in range(nep)
            if np.all(np.ptp(data[:, i * n:(i + 1) * n], axis=1) < thr)]
    if not keep:
        return None, 0, nep
    return (np.concatenate([data[:, i * n:(i + 1) * n] for i in keep], axis=1),
            len(keep), nep)


def features_rest(data_roi, sfreq):
    if data_roi is None or data_roi.shape[1] < int(2 * sfreq):
        return None
    freqs, p = welch(data_roi, fs=sfreq,
                     nperseg=min(int(2 * sfreq), data_roi.shape[1]), noverlap=0)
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
        f['alpha_peak_amp'] = np.max(pa[ar])
    return f


def process_subject(sub_key, meta_row, fp_set):
    """Full preprocessing + feature extraction for a single subject."""
    raw = mne.io.read_raw_eeglab(fp_set, preload=True, verbose=False)
    raw.filter(1.0, 45.0, fir_design='firwin', verbose=False)
    raw.notch_filter(freqs=[50], notch_widths=1, verbose=False)
    rn = {k: v for k, v in {'T3':'T7','T4':'T8','T5':'P7','T6':'P8'}.items()
          if k in raw.ch_names}
    if rn:
        raw.rename_channels(rn)
    raw.set_montage(mne.channels.make_standard_montage('standard_1020'),
                    on_missing='ignore', verbose=False)
    bads = detect_bad_channels(raw)
    if len(bads) > 4:
        return None, f'bads:{len(bads)}'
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
    ica.exclude = list(set(eog_inds + muscle_inds))
    n_excl = len(ica.exclude)
    ica.apply(raw, verbose=False)

    sfreq = raw.info['sfreq']
    out = {'sub_id': sub_key, 'group': meta_row['Group'],
           'sex': meta_row['Gender'], 'age': int(meta_row['Age']),
           'mmse': int(str(meta_row['MMSE']).strip()),
           'dur_s': float(raw.times[-1]),
           'n_bad_ch': len(bads), 'n_ica_excl': n_excl}
    for roi_name, roi_ch in ROIS.items():
        picks = mne.pick_channels(raw.ch_names, include=roi_ch)
        if len(picks) == 0:
            continue
        d = raw.get_data(picks=picks)
        d_clean, n_kept, _ = reject_epochs_2s(d, sfreq=sfreq)
        if d_clean is None:
            continue
        out[f'rest_{roi_name}_nep'] = n_kept
        ft = features_rest(d_clean, sfreq)
        if ft:
            for k, v in ft.items():
                out[f'rest_{roi_name}_{k}'] = v
    return out, None


# ============================================================
# LOSO cross-validation
# ============================================================
def loso_predict(X, y, model, y_int=None):
    loo = LeaveOneOut()
    preds, probs, trues = [], [], []
    is_xgb = isinstance(model, xgb.XGBClassifier)
    y_use = y_int if (is_xgb and y_int is not None) else y
    for train_idx, test_idx in loo.split(X):
        pipe = Pipeline([('imputer', SimpleImputer(strategy='median')),
                         ('scaler', StandardScaler()),
                         ('clf', model)])
        pipe.fit(X[train_idx], y_use[train_idx])
        if is_xgb:
            pred_int = pipe.predict(X[test_idx])[0]
            inv_label = {0: 'CN', 1: 'AD', 2: 'FTD'}
            preds.append(inv_label[int(pred_int)])
            trues.append(y[test_idx][0])
        else:
            preds.append(pipe.predict(X[test_idx])[0])
            trues.append(y[test_idx][0])
        try:
            probs.append(pipe.predict_proba(X[test_idx])[0])
        except Exception:
            probs.append([np.nan] * 3)
    return np.array(preds), np.array(probs), np.array(trues)


def bootstrap_ci(preds, trues, n_boot=10000, alpha=0.05, seed=42):
    n = len(trues)
    boot_acc = []
    rng = np.random.default_rng(seed)
    for _ in range(n_boot):
        idx = rng.choice(n, n, replace=True)
        if len(np.unique(trues[idx])) < 2:
            continue
        boot_acc.append(balanced_accuracy_score(trues[idx], preds[idx]))
    boot_acc = np.array(boot_acc)
    return (np.percentile(boot_acc, [100 * alpha / 2, 100 * (1 - alpha / 2)]),
            boot_acc.mean(), boot_acc.std())


def permutation_test(X, y, model, observed_acc, y_int=None, n_perm=500, seed=42):
    rng = np.random.default_rng(seed)
    perm_accs = []
    for _ in range(n_perm):
        perm_idx = rng.permutation(len(y))
        y_perm = y[perm_idx]
        y_int_perm = y_int[perm_idx] if y_int is not None else None
        preds, _, _ = loso_predict(X, y_perm, model, y_int_perm)
        perm_accs.append(balanced_accuracy_score(y_perm, preds))
    perm_accs = np.array(perm_accs)
    p = (np.sum(perm_accs >= observed_acc) + 1) / (n_perm + 1)
    return p, perm_accs


# ============================================================
# MAIN
# ============================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw_dir', required=True, help='ds004504 raw EEG (.set) directory')
    ap.add_argument('--photic_features', required=True,
                    help='features_ica.csv produced by pipeline_photic.py')
    ap.add_argument('--participants_tsv', required=True,
                    help='ds004504 participants.tsv')
    ap.add_argument('--output_dir', required=True)
    ap.add_argument('--n_boot', type=int, default=10000)
    ap.add_argument('--n_perm', type=int, default=500)
    args = ap.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    # Load participants metadata
    participants = pd.read_csv(args.participants_tsv, sep='\t')
    participants.columns = [c.strip() for c in participants.columns]
    participants['Group'] = participants['Group'].str.strip()
    participants['Gender'] = participants['Gender'].str.strip()
    P = {r['participant_id']: r for _, r in participants.iterrows()}

    # 1. Preprocess and extract resting features
    results, errors = [], []
    t0 = time.time()
    for i in range(1, 89):
        sub_key = f'sub-{i:03d}'
        if sub_key not in P:
            continue
        fp_set = os.path.join(args.raw_dir, sub_key, 'eeg',
                               f'{sub_key}_task-eyesclosed_eeg.set')
        if not os.path.exists(fp_set):
            errors.append((sub_key, 'missing'))
            continue
        try:
            out, err = process_subject(sub_key, P[sub_key], fp_set)
            if err:
                errors.append((sub_key, err))
                continue
            results.append(out)
        except Exception as e:
            errors.append((sub_key, str(e)[:60]))
        if i % 10 == 0:
            print(f'  {i}/88 | {time.time()-t0:.1f}s')

    df_rest = pd.DataFrame(results)
    df_rest.to_csv(os.path.join(args.output_dir, 'features_resting.csv'), index=False)
    print(f'\n{len(df_rest)} sujetos OK, {len(errors)} errors')

    # 2. Merge with photic features
    df_photic = pd.read_csv(args.photic_features)
    photic_cols = [c for c in df_photic.columns
                   if c.startswith(('post_', 'cent_', 'front_'))
                   and '_nep' not in c]
    df_photic_renamed = df_photic[['sub_id'] + photic_cols].copy()
    df_photic_renamed.columns = ['sub_id'] + [f'photic_{c}' for c in photic_cols]
    df_full = df_rest.merge(df_photic_renamed, on='sub_id', how='inner')
    df_full.to_csv(os.path.join(args.output_dir, 'features_merged.csv'), index=False)
    print(f'Merged: {len(df_full)} subjects with both conditions')

    # 3. LOSO with 5 classifiers
    df = df_full.copy()
    df['group_label'] = df['group'].map({'A': 'AD', 'C': 'CN', 'F': 'FTD'})
    y = df['group_label'].values
    label_map = {'CN': 0, 'AD': 1, 'FTD': 2}
    y_int = np.array([label_map[l] for l in y])

    rest_cols = [c for c in df.columns
                 if c.startswith('rest_') and not c.endswith('_nep')
                 and df[c].dtype in [np.float64, np.int64]]
    photic_cols = [c for c in df.columns
                   if c.startswith('photic_')
                   and df[c].dtype in [np.float64, np.int64]]
    feature_sets = {'rest_only': rest_cols, 'photic_only': photic_cols,
                    'combined': rest_cols + photic_cols}

    models = {
        'LogReg_ElasticNet': LogisticRegression(
            penalty='elasticnet', solver='saga', l1_ratio=0.5, C=1.0,
            max_iter=5000, class_weight='balanced'),
        'SVM_RBF': SVC(kernel='rbf', C=1.0, gamma='scale', probability=True,
                       class_weight='balanced', random_state=42),
        'RandomForest': RandomForestClassifier(
            n_estimators=300, min_samples_leaf=2, random_state=42,
            class_weight='balanced'),
        'GradBoost': GradientBoostingClassifier(
            n_estimators=200, max_depth=3, learning_rate=0.05, random_state=42),
        'XGBoost': xgb.XGBClassifier(
            n_estimators=200, max_depth=3, learning_rate=0.05,
            tree_method='hist', random_state=42, eval_metric='mlogloss',
            use_label_encoder=False, verbosity=0),
    }

    results_loso, predictions = [], {}
    for fs_name, fs_cols in feature_sets.items():
        X = df[fs_cols].values.astype(float)
        for m_name, model in models.items():
            preds, probs, trues = loso_predict(X, y, model, y_int)
            bal = balanced_accuracy_score(trues, preds)
            f1 = f1_score(trues, preds, average='macro')
            try:
                y_bin = pd.get_dummies(trues).values
                auc = roc_auc_score(y_bin, probs, multi_class='ovr',
                                    average='macro')
            except Exception:
                auc = np.nan
            results_loso.append({'features': fs_name, 'model': m_name,
                                  'bal_acc': bal, 'macro_f1': f1, 'auc': auc})
            predictions[(fs_name, m_name)] = (preds, probs, trues)
            print(f'  {fs_name:>12} | {m_name:>20} | bal_acc={bal:.3f}')

    res_df = pd.DataFrame(results_loso)
    res_df.to_csv(os.path.join(args.output_dir, 'loso_results.csv'), index=False)

    # 4. Bootstrap CI
    boot_results = []
    for (fs, m), (preds, _, trues) in predictions.items():
        (lo, hi), mean_acc, sd = bootstrap_ci(preds, trues, n_boot=args.n_boot)
        boot_results.append({'features': fs, 'model': m,
                             'bal_acc_boot_mean': mean_acc,
                             'bal_acc_boot_sd': sd,
                             'ci95_lo': lo, 'ci95_hi': hi})
    pd.DataFrame(boot_results).to_csv(
        os.path.join(args.output_dir, 'loso_bootstrap_ci.csv'), index=False)

    # 5. Permutation on best combined model
    best = res_df[res_df['features'] == 'combined'].sort_values(
        'bal_acc', ascending=False).iloc[0]
    best_model_name = best['model']
    print(f'\nBest combined: {best_model_name} ({best["bal_acc"]:.3f})')
    X_combined = df[feature_sets['combined']].values.astype(float)
    preds_obs, _, trues = predictions[('combined', best_model_name)]
    obs_acc = balanced_accuracy_score(trues, preds_obs)
    p_perm, _ = permutation_test(X_combined, y, models[best_model_name],
                                  obs_acc, y_int, n_perm=args.n_perm)
    print(f'Permutation p = {p_perm:.4f}')

    # 6. McNemar rest vs combined
    preds_r, _, tr_r = predictions[('rest_only', best_model_name)]
    preds_c, _, tr_c = predictions[('combined', best_model_name)]
    correct_r = (preds_r == tr_r).astype(int)
    correct_c = (preds_c == tr_c).astype(int)
    b01 = int(np.sum((correct_r == 0) & (correct_c == 1)))
    b10 = int(np.sum((correct_r == 1) & (correct_c == 0)))
    if b01 + b10 > 0:
        res = binomtest(min(b01, b10), b01 + b10, p=0.5)
        print(f'McNemar rest vs combined: p = {res.pvalue:.4f}')


if __name__ == '__main__':
    main()
