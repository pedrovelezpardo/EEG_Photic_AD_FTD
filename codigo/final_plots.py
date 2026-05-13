"""Figuras finales con resultados ajustados."""
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.formula.api as smf

OUT = "/tmp/proyecto/figuras"
df = pd.read_csv('/tmp/features/features_valid.csv')
df['group_label'] = df['group'].map({'A':'AD','C':'CN','F':'FTD'})
df['sex_M'] = (df['sex']=='M').astype(int)
ep_cols = [c for c in df.columns if c.endswith('_nep')]
df['n_epochs_total'] = df[ep_cols].sum(axis=1)
GROUP_ORDER = ['CN','AD','FTD']
COLORS = {'CN':'#2ca02c','AD':'#d62728','FTD':'#1f77b4'}

# ========================================================================
# FIGURA 8: Resumen visual de los dos hallazgos principales
# ========================================================================
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# Panel A: Driving Index a 10 Hz
ax = axes[0]
col = 'post_10Hz_di'
data = [df[(df['group_label']==g)&df[col].notna()][col].values for g in GROUP_ORDER]
positions = np.arange(len(GROUP_ORDER))
bp = ax.boxplot(data, positions=positions, widths=0.5, patch_artist=True, showmeans=True,
                  meanprops=dict(marker='D', markeredgecolor='black', markerfacecolor='gold', markersize=8))
for patch, g in zip(bp['boxes'], GROUP_ORDER):
    patch.set_facecolor(COLORS[g]); patch.set_alpha(0.65)
for i, (g, d) in enumerate(zip(GROUP_ORDER, data)):
    x = np.random.normal(i, 0.07, len(d))
    ax.scatter(x, d, color=COLORS[g], alpha=0.7, s=35, edgecolor='black', lw=0.5)
ax.set_xticks(positions); ax.set_xticklabels(GROUP_ORDER)
ax.set_ylabel("Driving Index a 10 Hz", fontsize=11)
ax.set_title("A. Respuesta fótica posterior a 10 Hz\n(ajustado: AD-CN p=0.032, FTD-CN p=0.024)", 
             fontsize=11, fontweight='bold')
ax.axhline(1, color='gray', ls='--', lw=0.5)
ax.grid(axis='y', alpha=0.3)
# Annotaciones de tamaño de efecto
ax.text(0.5, 0.97, "n = 27 CN / 27 AD / 17 FTD\n(modelo ajustado por edad y sexo)", 
        transform=ax.transAxes, va='top', ha='right', fontsize=9,
        bbox=dict(boxstyle='round', facecolor='white', alpha=0.85))

# Panel B: Theta/Alpha ratio
ax = axes[1]
col = 'post_10Hz_tar'
data = [df[(df['group_label']==g)&df[col].notna()][col].values for g in GROUP_ORDER]
bp = ax.boxplot(data, positions=positions, widths=0.5, patch_artist=True, showmeans=True,
                  meanprops=dict(marker='D', markeredgecolor='black', markerfacecolor='gold', markersize=8))
for patch, g in zip(bp['boxes'], GROUP_ORDER):
    patch.set_facecolor(COLORS[g]); patch.set_alpha(0.65)
for i, (g, d) in enumerate(zip(GROUP_ORDER, data)):
    x = np.random.normal(i, 0.07, len(d))
    ax.scatter(x, d, color=COLORS[g], alpha=0.7, s=35, edgecolor='black', lw=0.5)
ax.set_xticks(positions); ax.set_xticklabels(GROUP_ORDER)
ax.set_ylabel("Theta / Alpha Ratio", fontsize=11)
ax.set_title("B. Slowing posterior (theta/alpha)\n(ajustado: AD-CN p=0.001, FTD-CN p=0.001)", 
             fontsize=11, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

plt.suptitle("Hallazgos principales: AD y FTD muestran patrones similares de disfunción posterior\n"
             "(durante PHOTO 10Hz, canales O1, O2, P3, P4, Pz, T5, T6 con ojos cerrados)",
             fontsize=12, fontweight='bold', y=1.04)
plt.tight_layout()
plt.savefig(f'{OUT}/fig08_hallazgos_principales.png', dpi=150, bbox_inches='tight')
plt.close()

# ========================================================================
# FIGURA 9: Driving Index a todas las frecuencias con marcado de significancia
# ========================================================================
fig, ax = plt.subplots(figsize=(11, 6))
freqs_list = [5,10,15,20]
data_by_freq_grp = {}
for fHz in freqs_list:
    col = f'post_{fHz}Hz_di'
    if col not in df.columns: continue
    data_by_freq_grp[fHz] = {g: df[(df['group_label']==g)&df[col].notna()][col].values for g in GROUP_ORDER}

# Plot medias con error bars
x = np.arange(len(freqs_list))
width = 0.25
for i, g in enumerate(GROUP_ORDER):
    means = [np.mean(data_by_freq_grp[fHz][g]) for fHz in freqs_list]
    sems = [stats.sem(data_by_freq_grp[fHz][g]) for fHz in freqs_list]
    pos = x + (i-1)*width
    ax.bar(pos, means, width, yerr=sems, capsize=4, color=COLORS[g], edgecolor='black', lw=0.5,
            label=g, alpha=0.85)
# Marcar significancias (basado en modelo ajustado)
sig_marks = {10:'*'}  # solo 10 Hz es significativo
for fHz, mark in sig_marks.items():
    idx = freqs_list.index(fHz)
    ymax = max(np.mean(data_by_freq_grp[fHz][g])+stats.sem(data_by_freq_grp[fHz][g]) for g in GROUP_ORDER)
    ax.text(idx, ymax*1.1, mark, ha='center', fontsize=20, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels([f"PHOTO {f} Hz" for f in freqs_list])
ax.set_ylabel("Driving Index ± SEM", fontsize=11)
ax.set_title("Respuesta photic driving por frecuencia y grupo (canales posteriores)\n"
             "* p<0.05 ajustado por edad y sexo. Sin corrección FDR por frecuencia.",
             fontweight='bold')
ax.legend(loc='upper right')
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(f'{OUT}/fig09_di_por_freq_ajustado.png', dpi=150, bbox_inches='tight')
plt.close()

# ========================================================================
# FIGURA 10: Diagrama de efectos con CI95% (forest plot)
# ========================================================================
freqs_list = [5,10,15,20]
fig, ax = plt.subplots(figsize=(10, 6))
y_positions = []
labels = []
betas_AD = []; cis_AD = []
betas_FTD = []; cis_FTD = []
for i, fHz in enumerate(freqs_list):
    col = f'post_{fHz}Hz_di'
    df_use = df.dropna(subset=[col,'age','sex_M','n_epochs_total'])
    mod = smf.ols(f'{col} ~ C(group_label, Treatment("CN")) + age + sex_M + n_epochs_total', data=df_use).fit()
    for j,g in enumerate(['AD','FTD']):
        key = f'C(group_label, Treatment("CN"))[T.{g}]'
        beta = mod.params.get(key, np.nan)
        ci = mod.conf_int().loc[key].values if key in mod.params else [np.nan,np.nan]
        y_positions.append(i*3 + j)
        labels.append(f"{g}–CN @ {fHz}Hz")
        if g=='AD': betas_AD.append((y_positions[-1], beta, ci))
        else: betas_FTD.append((y_positions[-1], beta, ci))

for y, beta, ci in betas_AD:
    ax.errorbar(beta, y, xerr=[[beta-ci[0]],[ci[1]-beta]], fmt='o', color=COLORS['AD'],
                 markersize=10, capsize=5, capthick=2)
for y, beta, ci in betas_FTD:
    ax.errorbar(beta, y, xerr=[[beta-ci[0]],[ci[1]-beta]], fmt='s', color=COLORS['FTD'],
                 markersize=10, capsize=5, capthick=2)
ax.axvline(0, color='black', ls='-', lw=0.8)
ax.set_yticks(y_positions)
ax.set_yticklabels(labels)
ax.set_xlabel("Diferencia ajustada (β) en Driving Index respecto a CN [IC95%]", fontsize=11)
ax.set_title("Forest plot — efectos de grupo en Driving Index posterior por frecuencia\n"
             "Modelos ajustados por edad y sexo. Líneas que cruzan 0 son no significativas.",
             fontweight='bold')
ax.grid(axis='x', alpha=0.3)
# Anotar significancia
for y, beta, ci in betas_AD:
    if ci[0]*ci[1] > 0:  # ambos extremos del mismo lado
        ax.text(beta+0.2, y, '*', fontsize=18, color=COLORS['AD'], va='center')
for y, beta, ci in betas_FTD:
    if ci[0]*ci[1] > 0:
        ax.text(beta+0.2, y, '*', fontsize=18, color=COLORS['FTD'], va='center')
plt.tight_layout()
plt.savefig(f'{OUT}/fig10_forest_plot.png', dpi=150, bbox_inches='tight')
plt.close()

print("Figuras guardadas:")
for f in ['fig08_hallazgos_principales','fig09_di_por_freq_ajustado','fig10_forest_plot']:
    print(f"  {OUT}/{f}.png")
