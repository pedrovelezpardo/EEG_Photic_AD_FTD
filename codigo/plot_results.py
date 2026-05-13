"""Figuras de descripción de grupo y primer test estadístico exploratorio."""
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats

OUT_DIR = "/tmp/proyecto/figuras"
df = pd.read_csv('/tmp/features/features_valid.csv')
df['group_label'] = df['group'].map({'A':'AD','C':'CN','F':'FTD'})
GROUP_COLORS = {'AD':'#d62728','CN':'#2ca02c','FTD':'#1f77b4'}
GROUP_ORDER = ['CN','AD','FTD']

# ============================================================================
# Tabla 1: Demografía por grupo
# ============================================================================
print("="*70)
print("TABLA 1 — Características demográficas por grupo (n=48 hasta ahora)")
print("="*70)
print(f"\n{'Grupo':<6}{'n':>4}{'Sex M/F':>10}{'Edad μ±SD':>14}{'MMSE μ±SD':>14}{'Edad rango':>15}")
for g in GROUP_ORDER:
    sub = df[df['group_label']==g]
    sm = (sub['sex']=='M').sum(); sf = (sub['sex']=='F').sum()
    print(f"{g:<6}{len(sub):>4}{sm}/{sf:>5}  {sub['age'].mean():>5.1f}±{sub['age'].std():.1f}    "
          f"{sub['mmse'].mean():>5.1f}±{sub['mmse'].std():.1f}    [{sub['age'].min()}-{sub['age'].max()}]")

# Test de si edad y sexo difieren entre grupos
print(f"\nTest de Kruskal-Wallis (edad): H={stats.kruskal(*[df[df['group_label']==g]['age'].values for g in GROUP_ORDER])[0]:.2f}, p={stats.kruskal(*[df[df['group_label']==g]['age'].values for g in GROUP_ORDER])[1]:.4f}")
chi = stats.chi2_contingency(pd.crosstab(df['group_label'], df['sex']))
print(f"Chi² (sexo): χ²={chi.statistic:.2f}, p={chi.pvalue:.4f}")

# ============================================================================
# Figura 5: Driving Index por grupo y frecuencia (boxplot)
# ============================================================================
print("\n" + "="*70)
print("FIGURA 5 — Driving Index por grupo en cada frecuencia (ROI posterior)")
print("="*70)

fig, axes = plt.subplots(1, 4, figsize=(16, 5), sharey=True)
for ax, fHz in zip(axes, [5, 10, 15, 20]):
    col = f'post_{fHz}Hz_di'
    if col not in df.columns: continue
    data = [df[(df['group_label']==g) & df[col].notna()][col].values for g in GROUP_ORDER]
    bp = ax.boxplot(data, labels=GROUP_ORDER, patch_artist=True, widths=0.6, showmeans=True,
                     meanprops=dict(marker='D', markeredgecolor='black', markerfacecolor='yellow'))
    for patch, g in zip(bp['boxes'], GROUP_ORDER):
        patch.set_facecolor(GROUP_COLORS[g]); patch.set_alpha(0.6)
    # Puntos individuales con jitter
    for i, (g, d) in enumerate(zip(GROUP_ORDER, data)):
        x = np.random.normal(i+1, 0.05, len(d))
        ax.scatter(x, d, color=GROUP_COLORS[g], alpha=0.5, s=20, edgecolor='black', lw=0.3)
    ax.axhline(1.0, color='gray', ls='--', lw=0.8)
    ax.set_title(f"PHOTO {fHz} Hz", fontweight='bold')
    ax.grid(alpha=0.3, axis='y')
    if ax == axes[0]: ax.set_ylabel("Driving Index (canales posteriores)")
    # Kruskal-Wallis test
    valid_groups = [d for d in data if len(d) >= 3]
    if len(valid_groups) >= 2:
        H, p = stats.kruskal(*valid_groups)
        ax.text(0.5, 0.95, f"Kruskal-Wallis\np = {p:.3f}", transform=ax.transAxes,
                ha='center', va='top', fontsize=9,
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.85))
        print(f"  PHOTO {fHz}Hz: H={H:.2f}, p={p:.4f} | medias: " +
              " | ".join(f"{g}={d.mean():.2f}" for g,d in zip(GROUP_ORDER, data) if len(d)>0))
plt.suptitle(f"Driving Index por grupo y frecuencia de estímulo (n={len(df)}, ojos cerrados)",
             fontsize=12, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/fig05_driving_por_grupo.png", dpi=150, bbox_inches='tight')
plt.close()
print(f"  Guardado: fig05_driving_por_grupo.png")

# ============================================================================
# Figura 6: Potencia relativa por banda y grupo (reposo durante 20Hz como proxy)
# ============================================================================
fig, axes = plt.subplots(1, 4, figsize=(14, 4.5), sharey=True)
bands = ['delta','theta','alpha','beta']
for ax, b in zip(axes, bands):
    col = f'post_10Hz_Prel_{b}'
    if col not in df.columns: continue
    data = [df[(df['group_label']==g) & df[col].notna()][col].values for g in GROUP_ORDER]
    bp = ax.boxplot(data, labels=GROUP_ORDER, patch_artist=True, widths=0.6, showmeans=True,
                     meanprops=dict(marker='D', markeredgecolor='black', markerfacecolor='yellow'))
    for patch, g in zip(bp['boxes'], GROUP_ORDER):
        patch.set_facecolor(GROUP_COLORS[g]); patch.set_alpha(0.6)
    for i,(g,d) in enumerate(zip(GROUP_ORDER, data)):
        x = np.random.normal(i+1, 0.05, len(d))
        ax.scatter(x, d, color=GROUP_COLORS[g], alpha=0.5, s=18, edgecolor='black', lw=0.3)
    ax.set_title(b.upper(), fontweight='bold')
    if ax == axes[0]: ax.set_ylabel("Potencia relativa (proporción)")
    ax.grid(alpha=0.3, axis='y')
    valid_groups = [d for d in data if len(d) >= 3]
    if len(valid_groups) >= 2:
        H, p = stats.kruskal(*valid_groups)
        ax.text(0.5, 0.95, f"p = {p:.3f}", transform=ax.transAxes,
                ha='center', va='top', fontsize=9,
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.85))
plt.suptitle("Potencia relativa por banda durante PHOTO 10Hz, canales posteriores, ojos cerrados", y=1.04)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/fig06_bandas_por_grupo.png", dpi=150, bbox_inches='tight')
plt.close()

# ============================================================================
# Figura 7: Theta/Alpha ratio (marcador clásico de slowing posterior en AD)
# ============================================================================
fig, axes = plt.subplots(1, 4, figsize=(14, 4.5), sharey=True)
for ax, fHz in zip(axes, [5, 10, 15, 20]):
    col = f'post_{fHz}Hz_tar'
    if col not in df.columns: continue
    data = [df[(df['group_label']==g) & df[col].notna()][col].values for g in GROUP_ORDER]
    bp = ax.boxplot(data, labels=GROUP_ORDER, patch_artist=True, widths=0.6, showmeans=True)
    for patch, g in zip(bp['boxes'], GROUP_ORDER):
        patch.set_facecolor(GROUP_COLORS[g]); patch.set_alpha(0.6)
    for i,(g,d) in enumerate(zip(GROUP_ORDER, data)):
        x = np.random.normal(i+1, 0.05, len(d))
        ax.scatter(x, d, color=GROUP_COLORS[g], alpha=0.5, s=18, edgecolor='black', lw=0.3)
    ax.set_title(f"Durante PHOTO {fHz} Hz", fontweight='bold')
    if ax == axes[0]: ax.set_ylabel("Theta / Alpha ratio")
    ax.grid(alpha=0.3, axis='y')
    valid_groups = [d for d in data if len(d) >= 3]
    if len(valid_groups) >= 2:
        H, p = stats.kruskal(*valid_groups)
        ax.text(0.5, 0.95, f"p = {p:.3f}", transform=ax.transAxes,
                ha='center', va='top', fontsize=9,
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.85))
plt.suptitle("Theta/Alpha Ratio por grupo (slowing posterior, marcador clásico de AD)\n"
             "Hipótesis: AD > CN, FTD intermedio o similar a CN", y=1.04)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/fig07_theta_alpha_ratio.png", dpi=150, bbox_inches='tight')
plt.close()

# ============================================================================
# Test post-hoc Mann-Whitney pairwise para 10Hz driving index
# ============================================================================
print("\n" + "="*70)
print("TEST POST-HOC: comparaciones pairwise de Driving Index a 10 Hz")
print("="*70)
col = 'post_10Hz_di'
for g1 in GROUP_ORDER:
    for g2 in GROUP_ORDER:
        if g1>=g2: continue
        d1 = df[(df['group_label']==g1) & df[col].notna()][col].values
        d2 = df[(df['group_label']==g2) & df[col].notna()][col].values
        if len(d1)<3 or len(d2)<3: continue
        U, p = stats.mannwhitneyu(d1, d2)
        # Hedges' g
        n1,n2=len(d1),len(d2)
        s_pooled = np.sqrt(((n1-1)*d1.std()**2 + (n2-1)*d2.std()**2)/(n1+n2-2))
        g_hedges = (d1.mean()-d2.mean())/s_pooled * (1-3/(4*(n1+n2)-9))
        print(f"  {g1} vs {g2}: U={U:.0f} p={p:.4f} | medias {d1.mean():.2f} vs {d2.mean():.2f} | g={g_hedges:.2f}")

print("\nFIN")
