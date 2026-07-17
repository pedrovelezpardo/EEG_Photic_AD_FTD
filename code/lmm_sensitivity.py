"""LMM sobre todas las frecuencias — sin interacción (para evitar singularidad)."""
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
from scipy import stats

df = pd.read_csv('/tmp/work/features_merged.csv')
rename = {c: c.replace('photic_', '') for c in df.columns if c.startswith('photic_')}
df = df.rename(columns=rename)
df = df[df['post_10Hz_di'].notna()].copy()
df['group_label'] = df['group'].map({'C':'CN','A':'AD','F':'FTD'})
df['group_label'] = pd.Categorical(df['group_label'], categories=['CN','AD','FTD'])
df['sex_M'] = (df['sex']=='M').astype(int)
ep_cols = [c for c in df.columns if c.endswith('_nep')]
df['n_epochs_total'] = df[ep_cols].sum(axis=1)

freqs = [5, 10, 15, 20]
di_cols = [f'post_{f}Hz_di' for f in freqs]
long = df[['sub_id','group_label','age','sex_M','n_epochs_total'] + di_cols].melt(
    id_vars=['sub_id','group_label','age','sex_M','n_epochs_total'],
    value_vars=di_cols, var_name='freq_str', value_name='di'
)
long['freq'] = long['freq_str'].str.extract(r'(\d+)').astype(int)
long['freq_c'] = long['freq'] - 10  # centrar en 10Hz
long = long.dropna(subset=['di'])
print(f"Long format: {len(long)} obs")

def fit_lmm(y_col, label, use_interaction=False):
    print(f"\n--- {label} ---")
    if use_interaction:
        formula = f"{y_col} ~ C(group_label) * C(freq) + age + sex_M + n_epochs_total"
    else:
        formula = f"{y_col} ~ C(group_label) + C(freq) + age + sex_M + n_epochs_total"
    try:
        m = smf.mixedlm(formula, data=long, groups=long['sub_id']).fit(reml=True)
        # Extraer efectos de grupo
        for term in m.params.index:
            if 'group_label' in term and 'freq' not in term:
                b = m.params[term]
                se = m.bse[term]
                z = b/se
                p = 2*(1 - stats.norm.cdf(abs(z)))
                ci_lo, ci_hi = b - 1.96*se, b + 1.96*se
                print(f"  {term}: β={b:+.3f} SE={se:.3f} z={z:+.3f} p={p:.4f} 95%CI=[{ci_lo:+.3f},{ci_hi:+.3f}]")
        return m
    except Exception as e:
        print(f"  FAILED: {type(e).__name__}: {str(e)[:150]}")
        return None

# RAW
long['di_raw'] = long['di']
long['di_log'] = np.log1p(long['di'])

# Winsorización 5/95 por frecuencia
long['di_win'] = long['di'].copy()
for f in freqs:
    m0 = long['freq']==f
    lo, hi = np.percentile(long.loc[m0, 'di'], [5, 95])
    long.loc[m0, 'di_win'] = np.clip(long.loc[m0, 'di'], lo, hi)

print("="*70)
print("LMM SIN INTERACCIÓN (efecto principal de grupo, promediando frecuencias)")
print("="*70)
fit_lmm('di_raw', 'RAW DI', use_interaction=False)
fit_lmm('di_log', 'log(1+DI)', use_interaction=False)
fit_lmm('di_win', 'winsor 5/95 per freq', use_interaction=False)

print("\n" + "="*70)
print("LMM CON INTERACCIÓN (marginal @ 10Hz vía contraste)")
print("="*70)
# Con freq como continua puede evitar singularidad
def fit_lmm_marg(y_col, label):
    print(f"\n--- {label} ---")
    try:
        m = smf.mixedlm(f"{y_col} ~ C(group_label) * C(freq) + age + sex_M",
                        data=long, groups=long['sub_id']).fit(reml=True)
        # Reconstruir marginal en freq=10 usando efectos posthoc
        par = m.params
        cov = m.cov_params()
        # β_AD @ 10Hz = β_AD + β_AD:freq10 (donde freq10 puede aparecer como C(freq)[T.10])
        for grp in ['AD', 'FTD']:
            base = [k for k in par.index if 'group_label' in k and grp in k and ':' not in k]
            inter = [k for k in par.index if 'group_label' in k and grp in k and ':' in k and 'freq' in k and 'T.10' in k]
            if base and inter:
                b_marg = par[base[0]] + par[inter[0]]
                v = cov.loc[base[0], base[0]] + cov.loc[inter[0], inter[0]] + 2*cov.loc[base[0], inter[0]]
                se = np.sqrt(v)
                z = b_marg/se
                p = 2*(1 - stats.norm.cdf(abs(z)))
                print(f"  β_{grp} @ 10Hz (marginal): {b_marg:+.3f} SE={se:.3f} z={z:+.3f} p={p:.4f} 95%CI=[{b_marg-1.96*se:+.3f},{b_marg+1.96*se:+.3f}]")
        return m
    except Exception as e:
        print(f"  FAILED: {type(e).__name__}: {str(e)[:200]}")
        return None

fit_lmm_marg('di_raw', 'RAW DI (marginal @10Hz)')
fit_lmm_marg('di_log', 'log(1+DI) (marginal @10Hz)')
fit_lmm_marg('di_win', 'winsor (marginal @10Hz)')
