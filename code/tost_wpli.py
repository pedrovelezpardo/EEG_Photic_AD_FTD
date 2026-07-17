"""
TOST equivalence testing sobre wPLI post-front @ 10Hz (fronto-posterior alpha).
Sigue el mismo margen que usamos para DI (Lakens 2017): SESOI = d=0.5 Cohen's d.
Reporta también margen absoluto en unidades de wPLI.
"""
import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_csv('/tmp/work/wpli_10Hz.csv')
print(f"Total sujetos con wPLI @ 10Hz: {len(df)}")
print(df.groupby('group').size())

# Métrica clave: wpli post-front (fronto-posterior sync)
metric = 'wpli_10Hz_post_front'

groups = {}
for g in ['A', 'C', 'F']:
    x = df[df['group']==g][metric].dropna().values
    groups[g] = x
    print(f"\nGroup {g}: n={len(x)}, mean={x.mean():.3f}, sd={x.std(ddof=1):.3f}, "
          f"median={np.median(x):.3f}, IQR=[{np.percentile(x,25):.3f}, {np.percentile(x,75):.3f}]")

# ========= TOST con margen d=0.5 pooled SD ==========
def tost(x1, x2, sesoi_d=0.5, alpha=0.05):
    """
    Two One-Sided Tests (Schuirmann/Lakens).
    Bounds: -sesoi_d * pooled_sd  <=  mu1-mu2  <=  +sesoi_d * pooled_sd
    """
    n1, n2 = len(x1), len(x2)
    m1, m2 = x1.mean(), x2.mean()
    s1, s2 = x1.std(ddof=1), x2.std(ddof=1)
    pooled_sd = np.sqrt(((n1-1)*s1**2 + (n2-1)*s2**2) / (n1+n2-2))
    bound = sesoi_d * pooled_sd
    se_diff = pooled_sd * np.sqrt(1/n1 + 1/n2)
    diff = m1 - m2
    df_v = n1 + n2 - 2
    # H0_lower: mu1-mu2 <= -bound  (una-cola derecha)
    t_lower = (diff - (-bound)) / se_diff
    p_lower = 1 - stats.t.cdf(t_lower, df_v)
    # H0_upper: mu1-mu2 >= +bound (una-cola izquierda)
    t_upper = (diff - bound) / se_diff
    p_upper = stats.t.cdf(t_upper, df_v)
    p_tost = max(p_lower, p_upper)
    # 90% CI para la diferencia (equivalente TOST alpha=0.05)
    tcrit = stats.t.ppf(1-alpha, df_v)
    ci_lo = diff - tcrit * se_diff
    ci_hi = diff + tcrit * se_diff
    cohens_d = diff / pooled_sd
    return dict(diff=diff, pooled_sd=pooled_sd, bound=bound, se_diff=se_diff,
                cohens_d=cohens_d, ci90=(ci_lo, ci_hi),
                p_lower=p_lower, p_upper=p_upper, p_tost=p_tost)

def two_sample_ttest(x1, x2):
    t, p = stats.ttest_ind(x1, x2, equal_var=True)
    return t, p

print("\n" + "=" * 70)
print("wPLI @ 10Hz — fronto-posterior alpha (post_front)")
print("=" * 70)

# 3 comparaciones
pairs = [('A', 'C', 'AD vs CN'),
         ('F', 'C', 'FTD vs CN'),
         ('A', 'F', 'AD vs FTD')]

for g1, g2, label in pairs:
    r = tost(groups[g1], groups[g2])
    t, p = two_sample_ttest(groups[g1], groups[g2])
    print(f"\n{label}")
    print(f"  n({g1})={len(groups[g1])}, n({g2})={len(groups[g2])}")
    print(f"  mean diff = {r['diff']:+.4f}, pooled SD = {r['pooled_sd']:.4f}")
    print(f"  Cohen's d = {r['cohens_d']:+.3f}")
    print(f"  90% CI: [{r['ci90'][0]:+.4f}, {r['ci90'][1]:+.4f}]")
    print(f"  Equivalence bound (d=0.5): ±{r['bound']:.4f}")
    print(f"  TOST p = {r['p_tost']:.4f}  ({'EQUIVALENT' if r['p_tost']<0.05 else 'NOT equivalent'})")
    print(f"  Two-sided t-test: t={t:.3f}, p={p:.4f}")

# Reliability inference: no tenemos raw epochs, pero podemos argumentar por analogía
print("\n" + "=" * 70)
print("Reliability inference (argumento por analogía)")
print("=" * 70)
print("Split-half reliability del Driving Index @ 10Hz (misma épocas ~5s): ICC=0.06 (n=11)")
print("wPLI se calcula sobre las mismas épocas cortas; su varianza estimacional")
print("en épocas ≤10s es alta (Vinck et al 2011). Conclusión: reliability de wPLI")
print("por sujeto es probablemente baja y no podemos afirmar preservación.")
