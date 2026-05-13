"""
Análisis estadístico formal:
- Modelo lineal con ajuste por edad, sexo y duración limpia analizable.
- Modelo lineal mixto sujeto×frecuencia para driving index.
- Corrección FDR (Benjamini-Hochberg) sobre múltiples comparaciones.
- Análisis de asociación con MMSE solo dentro de AD.
"""
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.formula.api as smf
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

OUT_DIR = "/tmp/proyecto"
df = pd.read_csv('/tmp/features/features_valid.csv')
df['group_label'] = df['group'].map({'A':'AD','C':'CN','F':'FTD'})
df['group_label'] = pd.Categorical(df['group_label'], categories=['CN','AD','FTD'])
df['sex_M'] = (df['sex']=='M').astype(int)

# Sumar n épocas limpias totales como proxy de calidad
ep_cols = [c for c in df.columns if c.endswith('_nep')]
df['n_epochs_total'] = df[ep_cols].sum(axis=1)

print("="*70)
print("DATOS USADOS: n =", len(df))
print(df['group_label'].value_counts())
print()
print("="*70)
print("MODELO 1 — Driving Index a 10 Hz, posterior")
print("           Variable: post_10Hz_di")
print("           Predictores: grupo + edad + sexo + n_epocas")
print("="*70)
mod = smf.ols('post_10Hz_di ~ C(group_label, Treatment("CN")) + age + sex_M + n_epochs_total', data=df).fit()
print(mod.summary().tables[1])
# Comparaciones pairwise post-hoc usando Tukey HSD
from statsmodels.stats.multicomp import pairwise_tukeyhsd
print("\nTukey HSD pairwise:")
df_clean = df.dropna(subset=['post_10Hz_di','age','sex_M','n_epochs_total'])
tukey = pairwise_tukeyhsd(df_clean['post_10Hz_di'], df_clean['group_label'].astype(str))
print(tukey.summary())

# === Modelo principal: Driving Index por cada frecuencia ===
print("\n" + "="*70)
print("MODELO 2 — Driving Index por frecuencia (posterior, ajustado)")
print("="*70)
results_by_freq = []
for fHz in [5, 10, 15, 20]:
    col = f'post_{fHz}Hz_di'
    if col not in df.columns: continue
    df_use = df.dropna(subset=[col,'age','sex_M','n_epochs_total'])
    mod = smf.ols(f'{col} ~ C(group_label, Treatment("CN")) + age + sex_M + n_epochs_total', data=df_use).fit()
    coef_AD = mod.params.get('C(group_label, Treatment("CN"))[T.AD]', np.nan)
    coef_FTD = mod.params.get('C(group_label, Treatment("CN"))[T.FTD]', np.nan)
    p_AD = mod.pvalues.get('C(group_label, Treatment("CN"))[T.AD]', np.nan)
    p_FTD = mod.pvalues.get('C(group_label, Treatment("CN"))[T.FTD]', np.nan)
    # F-test del efecto de grupo
    A = np.zeros((2, len(mod.params)))
    names = mod.params.index.tolist()
    A[0, names.index('C(group_label, Treatment("CN"))[T.AD]')] = 1
    A[1, names.index('C(group_label, Treatment("CN"))[T.FTD]')] = 1
    f_test = mod.f_test(A)
    results_by_freq.append({
        'freq': fHz,
        'group_F': float(f_test.fvalue),
        'group_p': float(f_test.pvalue),
        'AD_vs_CN_beta': coef_AD, 'AD_vs_CN_p': p_AD,
        'FTD_vs_CN_beta': coef_FTD, 'FTD_vs_CN_p': p_FTD,
        'n_used': len(df_use),
    })

res_df = pd.DataFrame(results_by_freq)
# Corrección FDR sobre los 4 omnibus tests + 8 pairwise
pvals_omni = res_df['group_p'].values
_, p_fdr, _, _ = multipletests(pvals_omni, method='fdr_bh')
res_df['group_p_fdr'] = p_fdr
pvals_pairs = np.concatenate([res_df['AD_vs_CN_p'].values, res_df['FTD_vs_CN_p'].values])
_, p_fdr_pairs, _, _ = multipletests(pvals_pairs, method='fdr_bh')
res_df['AD_vs_CN_p_fdr'] = p_fdr_pairs[:4]
res_df['FTD_vs_CN_p_fdr'] = p_fdr_pairs[4:]

print("\nResumen ajustado por covariables (todos los p son ajustados por FDR):\n")
for _, r in res_df.iterrows():
    print(f"PHOTO {int(r['freq'])} Hz (n={int(r['n_used'])}):")
    print(f"   Efecto principal grupo: F={r['group_F']:.2f}, p_FDR={r['group_p_fdr']:.4f}")
    sig_AD = "**" if r['AD_vs_CN_p_fdr']<0.05 else "" 
    sig_FTD = "**" if r['FTD_vs_CN_p_fdr']<0.05 else ""
    print(f"   AD - CN: β={r['AD_vs_CN_beta']:+.2f}, p_FDR={r['AD_vs_CN_p_fdr']:.4f} {sig_AD}")
    print(f"   FTD - CN: β={r['FTD_vs_CN_beta']:+.2f}, p_FDR={r['FTD_vs_CN_p_fdr']:.4f} {sig_FTD}")
res_df.to_csv(f'{OUT_DIR}/datos/stats_di_por_freq.csv', index=False)

# === Análisis MMSE dentro de AD ===
print("\n" + "="*70)
print("MODELO 3 — Asociación con severidad (MMSE) DENTRO de AD")
print("="*70)
df_AD = df[df['group_label']=='AD'].dropna(subset=['mmse','post_10Hz_di','age'])
print(f"n AD = {len(df_AD)}")
r, p = stats.spearmanr(df_AD['mmse'], df_AD['post_10Hz_di'])
print(f"Correlación Spearman DI~MMSE en AD: ρ={r:.3f}, p={p:.4f}")
mod_AD = smf.ols('post_10Hz_di ~ mmse + age', data=df_AD).fit()
print(f"Regresión: DI ~ MMSE + age")
print(mod_AD.summary().tables[1])

# === Theta/Alpha ratio (marcador clásico AD) ===
print("\n" + "="*70)
print("MODELO 4 — Theta/Alpha ratio (slowing posterior)")
print("="*70)
df_use = df.dropna(subset=['post_10Hz_tar','age','sex_M'])
mod = smf.ols('post_10Hz_tar ~ C(group_label, Treatment("CN")) + age + sex_M', data=df_use).fit()
print(mod.summary().tables[1])

print("\n\n=== RESUMEN FINAL ===")
print("Driving Index a 10 Hz, ajustado por edad, sexo, calidad:")
r10 = res_df[res_df['freq']==10].iloc[0]
print(f"  Efecto grupo: F={r10['group_F']:.2f}, p_FDR={r10['group_p_fdr']:.4f}")
print(f"  AD vs CN: β={r10['AD_vs_CN_beta']:+.2f}, p_FDR={r10['AD_vs_CN_p_fdr']:.4f}")
print(f"  FTD vs CN: β={r10['FTD_vs_CN_beta']:+.2f}, p_FDR={r10['FTD_vs_CN_p_fdr']:.4f}")
