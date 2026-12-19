"""Numerical verification of every quantitative claim in meta_labeling_sharpe.tex.

Run:  python verify.py          (needs numpy, scipy)
Each block prints the theoretical value next to a Monte Carlo or brute-force value.
"""
import numpy as np
from scipy import integrate, optimize, stats

rng = np.random.default_rng(20261219)


# ---------------------------------------------------------------- closed forms
def kappa(mu, m2):
    return mu**2 / m2


def sharpe_fixed(n, mu, m2):
    """Annualised Sharpe with a fixed number n of primary signals (Theorem 1)."""
    return np.sqrt(n) * mu / np.sqrt(m2 - mu**2)


def sharpe_dispersion(nu, D, mu, m2):
    """Annualised Sharpe with a random signal count of mean nu and dispersion D (Theorem 2)."""
    return np.sqrt(nu) * mu / np.sqrt(m2 - (1 - D) * mu**2)


def moments(p, a, b, pp=1.0, pm=-1.0):
    A, B = p * a, (1 - p) * b
    return A * pp + B * pm, A * pp**2 + B * pm**2


def sharpe_plugin(n, p, a, b, pp=1.0, pm=-1.0):
    """Book formula (Section 15.3) with p -> p', n -> n q."""
    A, B = p * a, (1 - p) * b
    q, pr = A + B, A / (A + B)
    return np.sqrt(n * q) * ((pp - pm) * pr + pm) / ((pp - pm) * np.sqrt(pr * (1 - pr)))


def mc_sharpe(p, a, b, n, pp=1.0, pm=-1.0, years=200_000, arrivals="fixed"):
    if arrivals == "fixed":
        counts = np.full(years, n)
    else:
        counts = rng.poisson(n, size=years)
    N = counts.sum()
    win = rng.random(N) < p
    take = np.where(win, rng.random(N) < a, rng.random(N) < b)
    r = np.where(win, pp, pm) * take
    idx = np.repeat(np.arange(years), counts)
    yearly = np.bincount(idx, weights=r, minlength=years)
    return yearly.mean() / yearly.std(ddof=1)


print("=" * 78)
print("A. Theorem 1 / Theorem 2: exact Sharpe vs plug-in vs Monte Carlo")
print("=" * 78)
cases = [
    (0.55, 1.0, 1.0, 250, 1.0, -1.0),
    (0.55, 0.80, 0.50, 250, 1.0, -1.0),
    (0.52, 0.70, 0.40, 500, 1.0, -1.0),
    (0.60, 0.90, 0.30, 100, 1.0, -1.0),
    (0.70, 0.85, 0.45, 260, 0.005, -0.01),
]
print(f"{'p':>5} {'TPR':>5} {'FPR':>5} {'n':>4} {'pi+':>6} {'pi-':>6} | {'plug-in':>8} {'exact':>8} {'MC':>8} | {'Poisson':>8} {'MC-Pois':>8}")
for p, a, b, n, pp, pm in cases:
    mu, m2 = moments(p, a, b, pp, pm)
    ex = sharpe_fixed(n, mu, m2)
    pl = sharpe_plugin(n, p, a, b, pp, pm)
    mc = mc_sharpe(p, a, b, n, pp, pm)
    po = sharpe_dispersion(n, 1.0, mu, m2)
    mcp = mc_sharpe(p, a, b, n, pp, pm, arrivals="poisson")
    print(f"{p:5.2f} {a:5.2f} {b:5.2f} {n:4d} {pp:6.3f} {pm:6.3f} | {pl:8.3f} {ex:8.3f} {mc:8.3f} | {po:8.3f} {mcp:8.3f}")

print("\nRatio identity theta/theta_plugin = sqrt((1-rho^2)/(1-q rho^2)):")
for p, a, b, n, pp, pm in cases[1:]:
    mu, m2 = moments(p, a, b, pp, pm)
    A, B = p * a, (1 - p) * b
    q = A + B
    rho2 = (mu / q) ** 2 / (m2 / q)
    lhs = sharpe_fixed(n, mu, m2) / sharpe_plugin(n, p, a, b, pp, pm)
    print(f"  p={p}, TPR={a}, FPR={b}: ratio={lhs:.6f}, formula={np.sqrt((1-rho2)/(1-q*rho2)):.6f}")

print("\n" + "=" * 78)
print("B. Theorem 3: improvement boundary alpha*(beta) and the plug-in 'false improvement' region")
print("=" * 78)
p = 0.55
e = (2 * p - 1) ** 2
for beta in [0.0, 0.2, 0.5, 0.8, 1.0]:
    y = (1 - p) * beta
    x = y + e / 2 + np.sqrt(e**2 / 4 + 2 * e * y)
    a_star = x / p
    k = (x - y) ** 2 / (x + y)
    print(f"  beta={beta:.1f}: alpha*={a_star:.6f}, kappa on boundary={k:.6f}, (2p-1)^2={e:.6f}")
n = 250
th0 = sharpe_fixed(n, *moments(p, 1, 1))
found = []
for a in np.linspace(0.05, 1, 96):
    for b in np.linspace(0.01, 1, 100):
        if a <= b:
            continue
        ex = sharpe_fixed(n, *moments(p, a, b))
        pl = sharpe_plugin(n, p, a, b)
        if pl > th0 > ex:
            found.append((a, b, pl, ex))
print(f"  theta_0={th0:.4f}; grid points where plug-in says 'improves' but exact says 'worse': {len(found)}")
if found:
    a, b, pl, ex = found[len(found) // 2]
    print(f"  example: TPR={a:.3f}, FPR={b:.3f}: plug-in={pl:.4f} > theta_0={th0:.4f} > exact={ex:.4f}")
    print(f"           MC check of exact: {mc_sharpe(p, a, b, n):.4f}")

print("\n" + "=" * 78)
print("C. Theorems 4-6: Sharpe-optimal threshold for a calibrated meta-probability (symmetric)")
print("=" * 78)


def binormal_setup(p, delta):
    """Meta-score Z | win ~ N(delta,1), Z | loss ~ N(0,1); calibrated C = P(win | Z)."""
    L0 = np.log(p / (1 - p))
    C = lambda z: 1 / (1 + np.exp(-(L0 + delta * z - delta**2 / 2)))
    # integrate over z >= z0
    def A_of(z0):
        return p * stats.norm.sf(z0 - delta)

    def B_of(z0):
        return (1 - p) * stats.norm.sf(z0)

    return C, A_of, B_of


for p, delta in [(0.55, 1.0), (0.52, 0.6), (0.60, 1.5)]:
    C, A_of, B_of = binormal_setup(p, delta)
    kap = lambda z0: (A_of(z0) - B_of(z0)) ** 2 / (A_of(z0) + B_of(z0))
    zs = np.linspace(-8, 8, 160_001)
    ks = kap(zs)
    i = np.argmax(ks)
    z_opt = zs[i]
    A, B = A_of(z_opt), B_of(z_opt)
    p_prime = A / (A + B)
    c_opt = C(z_opt)
    c_formula = (1 + 2 * p_prime) / 4
    # tangency: ROC slope = likelihood ratio at threshold
    lr = stats.norm.pdf(z_opt - delta) / stats.norm.pdf(z_opt)
    slope_formula = (1 - p) / p * (1 + 2 * p_prime) / (3 - 2 * p_prime)
    n = 250
    th_opt = np.sqrt(n) * np.sqrt(ks[i] / (1 - ks[i]))
    th_0 = np.sqrt(n) * np.sqrt(e_ / (1 - e_)) if (e_ := (2 * p - 1) ** 2) else 0
    # threshold at calibrated 0.5 (accuracy / Bayes rule)
    z_half = optimize.brentq(lambda z: C(z) - 0.5, -50, 50)
    k_half = kap(z_half)
    th_half = np.sqrt(n) * np.sqrt(k_half / (1 - k_half))
    auc = stats.norm.cdf(delta / np.sqrt(2))
    print(f"  p={p}, delta={delta} (AUC={auc:.3f}):")
    print(f"     brute-force optimal calibrated threshold c* = {c_opt:.5f};  (1+2p')/4 = {c_formula:.5f}  (p'={p_prime:.4f})")
    print(f"     ROC slope at optimum = {lr:.5f};  tangency formula = {slope_formula:.5f}")
    print(f"     Sharpe (n=250): no filter {th_0:.3f} | threshold 0.5 {th_half:.3f} | threshold c* {th_opt:.3f}")
    # uniqueness condition: m'(t) < 2 where m(t)=E[C | C>=t]; check numerically in z-parametrisation
    zz = np.linspace(-6, 6, 4001)
    mt = A_of(zz) / (A_of(zz) + B_of(zz))  # E[C | C>=C(z)] equals precision of traded set
    tt = C(zz)
    dm = np.gradient(mt, tt)
    print(f"     max_t dE[C|C>=t]/dt over grid = {np.nanmax(dm):.4f}  (uniqueness needs < 2)")
    # number of local maxima of kappa along the grid, ignoring the far tails where the
    # traded fraction rounds to 0 or 1 and kappa only moves at machine precision
    s_all = A_of(zs) + B_of(zs)
    ok = (s_all > 1e-9) & (s_all < 1 - 1e-9)
    kk = ks[ok]
    loc = np.sum((kk[1:-1] > kk[:-2] + 1e-12) & (kk[1:-1] > kk[2:] + 1e-12))
    print(f"     local maxima of kappa(threshold): {loc}")

print("\n  Monte Carlo of the filtered strategy (p=0.55, delta=1, n=250):")
p, delta, n = 0.55, 1.0, 250
C, A_of, B_of = binormal_setup(p, delta)
kap = lambda z0: (A_of(z0) - B_of(z0)) ** 2 / (A_of(z0) + B_of(z0))
z_star = optimize.minimize_scalar(lambda z: -kap(z), bounds=(-5, 5), method="bounded").x
years = 100_000
win = rng.random((years, n)) < p
z = rng.standard_normal((years, n)) + delta * win
cprob = C(z)
for label, t in [("trade all", -np.inf), ("c >= 0.5", 0.5), (f"c >= c*={C(z_star):.4f}", C(z_star))]:
    take = cprob >= t
    r = np.where(win, 1.0, -1.0) * take
    yr = r.sum(1)
    zt = -np.inf if t == -np.inf else optimize.brentq(lambda zz: C(zz) - t, -50, 50)
    k = kap(zt) if np.isfinite(zt) else (2 * p - 1) ** 2
    print(f"     {label:22s}: MC Sharpe {yr.mean()/yr.std(ddof=1):.3f}   theory {np.sqrt(n*k/(1-k)):.3f}")

print("\n" + "=" * 78)
print("D. Theorem 5 (asymmetric payoffs): optimal threshold fixed point r(t*) = mu(t*)/(2 m2(t*))")
print("=" * 78)
pp, pm = 0.005, -0.01
a_, b_ = 14.0, 6.0  # C ~ Beta(14,6), mean 0.7 = book's example precision
G = stats.beta(a_, b_)
m_c = lambda c: c * pp + (1 - c) * pm
v_c = lambda c: c * pp**2 + (1 - c) * pm**2
mu_t = lambda t: integrate.quad(lambda c: m_c(c) * G.pdf(c), t, 1)[0]
m2_t = lambda t: integrate.quad(lambda c: v_c(c) * G.pdf(c), t, 1)[0]
kap_t = lambda t: mu_t(t) ** 2 / m2_t(t)
ts = np.linspace(0.3, 0.99, 1381)
kv = np.array([kap_t(t) for t in ts])
t_bf = ts[np.argmax(kv)]
H = lambda t: m_c(t) / v_c(t) - mu_t(t) / (2 * m2_t(t))
t_fp = optimize.brentq(H, 0.5, 0.95)
lam = mu_t(t_fp) / (2 * m2_t(t_fp))
c_closed = (lam * pm**2 - pm) / ((pp - pm) * (1 - lam * (pp + pm)))
c_be = -pm / (pp - pm)
print(f"  brute-force argmax kappa: t = {t_bf:.4f}; root of r(t)=lambda(t): {t_fp:.5f}; closed form c*(lambda) = {c_closed:.5f}")
print(f"  break-even probability = {c_be:.4f} < c*  (Corollary: optimal threshold exceeds break-even)")
n = 260
print(f"  Sharpe (n=260): trade all {np.sqrt(n*kap_t(0)/(1-kap_t(0))):.3f} | trade if c >= break-even {np.sqrt(n*kap_t(c_be)/(1-kap_t(c_be))):.3f} | c* {np.sqrt(n*kap_t(t_fp)/(1-kap_t(t_fp))):.3f}")

print("\n" + "=" * 78)
print("E. Theorem 8: delta-method standard error of the estimated per-signal Sharpe")
print("=" * 78)
for p, a, b, m in [(0.55, 0.8, 0.5, 2000), (0.6, 0.9, 0.3, 1000), (0.55, 1, 1, 1500)]:
    A, B = p * a, (1 - p) * b
    S, D = A + B, A - B
    var_theory = S * (S**2 - 0.75 * D**2 - 0.25 * S * D**2) / (S - D**2) ** 3 / m
    reps = 40_000
    counts = rng.multinomial(m, [A, B, 1 - A - B], size=reps) / m
    Ah, Bh = counts[:, 0], counts[:, 1]
    phih = (Ah - Bh) / np.sqrt(Ah + Bh - (Ah - Bh) ** 2)
    print(f"  p={p}, TPR={a}, FPR={b}, m={m}: sd theory {np.sqrt(var_theory):.5f}  MC {phih.std(ddof=1):.5f}")
print("\n" + "=" * 78)
print("F. Corollary (paired test): standard error of phi_ML_hat - phi_0_hat from one confusion matrix")
print("=" * 78)
for p, a, b, m in [(0.55, 0.8, 0.5, 2000), (0.6, 0.9, 0.3, 1000), (0.55, 0.27, 0.22, 5000)]:
    A, B, Cfn = p * a, (1 - p) * b, p * (1 - a)
    q, eta = A + B, A - B
    k = (q - eta**2) ** 1.5
    g_ml = np.array([(q - eta / 2) / k, -(q + eta / 2) / k, 0.0])
    g0 = 1 / (4 * (p * (1 - p)) ** 1.5)
    g = g_ml - np.array([g0, 0.0, g0])
    cell = np.array([A, B, Cfn])
    Sig = np.diag(cell) - np.outer(cell, cell)
    sd_theory = np.sqrt(g @ Sig @ g / m)
    reps = 40_000
    cnt = rng.multinomial(m, [A, B, Cfn, 1 - A - B - Cfn], size=reps) / m
    Ah, Bh, Ch = cnt[:, 0], cnt[:, 1], cnt[:, 2]
    ph = Ah + Ch
    phi_ml = (Ah - Bh) / np.sqrt(Ah + Bh - (Ah - Bh) ** 2)
    phi_0 = (2 * ph - 1) / (2 * np.sqrt(ph * (1 - ph)))
    diff = phi_ml - phi_0
    true = eta / np.sqrt(q - eta**2) - (2 * p - 1) / (2 * np.sqrt(p * (1 - p)))
    print(f"  p={p}, TPR={a}, FPR={b}, m={m}: Delta={true:+.5f}  sd theory {sd_theory:.5f}  MC {diff.std(ddof=1):.5f}  z={true/sd_theory:+.2f}")
print("\nDone.")
