"""
Análisis de sensibilidad para el efecto de grupo sobre Driving Index @ 10 Hz.
Replica el modelo lineal principal (m1) del análisis original con 3 versiones:
  (a) DI raw
  (b) log(1 + DI)
  (c) Winsorización 5/95%
Y agrega el modelo mixto sobre todas las frecuencias.
"""
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import statsmodels.api as sm
from scipy import stats

df = pd.read_csv('/tmp/work/features_merged.csv')

# Renombrar columnas al esquema del R script (post_10Hz_di, no photic_post_10Hz_di)
rename = {c: c.replace('photic_', '') for c in df.columns if c.startswith('photic_')}
df = df.rename(columns=rename)

# Filtrar a los sujetos con DI @ 10Hz post
df = df[df['post_10Hz_di'].notna()].copy()

# Codificar grupo
df['group_label'] = df['group'].map({'C':'CN','A':'AD','F':'FTD'})
df['group_label'] = pd.Categorical(df['group_label'], categories=['CN','AD','FTD'], ordered=False)
df['sex_M'] = (df['sex']=='M').astype(int)

# n_epochs_total = suma de _nep
ep_cols = [c for c in df.columns if c.endswith('_nep')]
df['n_epochs_total'] = df[ep_cols].sum(axis=1)

print("n por grupo (con DI 10Hz post disponible):")
print(df['group_label'].value_counts())

# ================ MODELO 1: OLS a 10 Hz post =============
print("\n" + "="*70)
print("MODELO 1: DI @ 10 Hz post ~ group + age + sex + n_epochs_total")
print("="*70)

def fit_ols(y, df_local, label):
    df_local = df_local.copy()
    df_local['_y'] = y
    m = smf.ols("_y ~ C(group_label, Treatment(reference='CN')) + age + sex_M + n_epochs_total",
                data=df_local).fit()
    res = pd.DataFrame({
        'term': m.params.index,
        'estimate': m.params.values,
        'std.error': m.bse.values,
        't': m.tvalues.values,
        'p.value': m.pvalues.values,
        'ci_lo': m.conf_int()[0].values,
        'ci_hi': m.conf_int()[1].values,
    })
    res = res[res['term'].str.contains('group_label')]
    print(f"\n--- {label} ---")
    print(res.to_string(index=False))
    return m, res

y_raw = df['post_10Hz_di'].values
y_log = np.log1p(df['post_10Hz_di'].values)  # log(1 + DI)

# Winsorización 5/95%
lo, hi = np.percentile(y_raw, [5, 95])
y_win = np.clip(y_raw, lo, hi)
print(f"\nWinsor 5/95 bounds: [{lo:.3f}, {hi:.3f}]")

m_raw, r_raw = fit_ols(y_raw, df, "RAW DI")
m_log, r_log = fit_ols(y_log, df, "log(1+DI)")
m_win, r_win = fit_ols(y_win, df, "Winsorized 5/95%")

# Rank-based Kruskal-Wallis + post-hoc Mann-Whitney con Bonferroni
print("\n--- Kruskal-Wallis (rank-based) ---")
groups_dict = {g: df[df['group_label']==g]['post_10Hz_di'].values for g in ['CN','AD','FTD']}
H, p_kw = stats.kruskal(*groups_dict.values())
print(f"H={H:.3f}, p={p_kw:.4f}")
print("Post-hoc Mann-Whitney (Bonferroni-corrected, 3 comparisons):")
for a, b in [('CN','AD'),('CN','FTD'),('AD','FTD')]:
    u, p = stats.mannwhitneyu(groups_dict[a], groups_dict[b], alternative='two-sided')
    p_adj = min(1.0, p * 3)
    print(f"  {a} vs {b}: U={u:.1f}, p={p:.4f}, p_bonf={p_adj:.4f}")

# ============ MODELO 2: LMM sobre 4 frecuencias =============
print("\n" + "="*70)
print("MODELO 2: LMM di ~ group * freq + covar + (1|sub_id)")
print("="*70)

freqs = [5, 10, 15, 20]
di_cols = [f'post_{f}Hz_di' for f in freqs]
long = df[['sub_id','group_label','age','sex_M','n_epochs_total'] + di_cols].melt(
    id_vars=['sub_id','group_label','age','sex_M','n_epochs_total'],
    value_vars=di_cols, var_name='freq_str', value_name='di'
)
long['freq'] = long['freq_str'].str.extract(r'(\d+)').astype(int)
long['freq_f'] = pd.Categorical(long['freq'].astype(str), categories=['5','10','15','20'])
long = long.dropna(subset=['di'])
print(f"Long format: {len(long)} obs, {long['sub_id'].nunique()} sujetos")

def fit_lmm(y_col, long_local, label):
    print(f"\n--- {label} ---")
    # MixedLM: di ~ group + freq + group:freq + covar, random intercept sub
    m = smf.mixedlm(f"{y_col} ~ C(group_label, Treatment('CN')) * C(freq_f) + age + sex_M + n_epochs_total",
                    data=long_local, groups=long_local['sub_id']).fit(reml=True, method='lbfgs')
    # Extraer efecto de grupo dentro de 10Hz: β_AD_10 = β_AD + β_AD:freq10
    par = m.params
    # Recuperar contraste marginal a 10 Hz
    from itertools import combinations
    # Post-hoc: contraste AD-CN | freq=10
    # Suma de coefs: group_label[AD] (base) + group_label[AD]:freq_f[10] (interacción)
    ad_base_key = [k for k in par.index if 'group_label' in k and 'AD' in k and 'freq_f' not in k]
    ftd_base_key = [k for k in par.index if 'group_label' in k and 'FTD' in k and 'freq_f' not in k]
    ad_int_10 = [k for k in par.index if 'group_label' in k and 'AD' in k and 'freq_f' in k and 'T.10' in k]
    ftd_int_10 = [k for k in par.index if 'group_label' in k and 'FTD' in k and 'freq_f' in k and 'T.10' in k]
    
    if ad_base_key and ad_int_10:
        b_AD10 = par[ad_base_key[0]] + par[ad_int_10[0]]
        # var(sum) = var1+var2+2cov
        cov = m.cov_params()
        v = cov.loc[ad_base_key[0], ad_base_key[0]] + cov.loc[ad_int_10[0], ad_int_10[0]] \
            + 2*cov.loc[ad_base_key[0], ad_int_10[0]]
        se = np.sqrt(v)
        z = b_AD10 / se
        p_z = 2*(1 - stats.norm.cdf(abs(z)))
        print(f"  β_AD @ 10Hz = {b_AD10:+.3f} (SE={se:.3f}, z={z:.3f}, p={p_z:.4f})")
    if ftd_base_key and ftd_int_10:
        b_FTD10 = par[ftd_base_key[0]] + par[ftd_int_10[0]]
        cov = m.cov_params()
        v = cov.loc[ftd_base_key[0], ftd_base_key[0]] + cov.loc[ftd_int_10[0], ftd_int_10[0]] \
            + 2*cov.loc[ftd_base_key[0], ftd_int_10[0]]
        se = np.sqrt(v)
        z = b_FTD10 / se
        p_z = 2*(1 - stats.norm.cdf(abs(z)))
        print(f"  β_FTD @ 10Hz = {b_FTD10:+.3f} (SE={se:.3f}, z={z:.3f}, p={p_z:.4f})")
    return m

# Raw / log / winsorized — usar try para evitar singularidad de statsmodels
# (nota: para un análisis LMM más robusto, ver lmm_sensitivity.py)
for label, ycol in [('LMM raw DI', 'di'),
                    ('LMM log(1+DI)', 'di_log'),
                    ('LMM winsorized 5/95', 'di_win')]:
    if ycol == 'di_log':
        long['di_log'] = np.log1p(long['di'])
    if ycol == 'di_win':
        long['di_win'] = long['di'].copy()
        for f in [5, 10, 15, 20]:
            m0 = long['freq']==f
            lo, hi = np.percentile(long.loc[m0, 'di'], [5, 95])
            long.loc[m0, 'di_win'] = np.clip(long.loc[m0, 'di'], lo, hi)
    try:
        fit_lmm(ycol, long, label)
    except Exception as e:
        print(f"  {label}: LMM failed ({type(e).__name__}); use lmm_sensitivity.py for full LMM analysis")

# Summary tabla
print("\n" + "="*70)
print("RESUMEN SENSITIVITY — DI @ 10 Hz (modelo OLS ajustado)")
print("="*70)
summary_rows = []
for lbl, res in [('raw', r_raw), ('log(1+DI)', r_log), ('winsor 5/95', r_win)]:
    for _, row in res.iterrows():
        term_clean = row['term'].replace("C(group_label, Treatment(reference='CN'))[T.", '').replace(']', '')
        summary_rows.append({
            'analysis': lbl,
            'group': term_clean,
            'beta': f"{row['estimate']:+.3f}",
            'SE': f"{row['std.error']:.3f}",
            'CI95': f"[{row['ci_lo']:+.3f}, {row['ci_hi']:+.3f}]",
            't': f"{row['t']:.2f}",
            'p': f"{row['p.value']:.4f}",
        })
sum_df = pd.DataFrame(summary_rows)
print(sum_df.to_string(index=False))

# Guardar tabla
sum_df.to_csv('/tmp/work/sensitivity_di_table.csv', index=False)
print("\nGuardado en /tmp/work/sensitivity_di_table.csv")
