"""Draw the 'how picky should the filter be?' figure used in the README.

Toy example from the paper (Table 2, first row): the primary model wins 55% of the time,
the meta model's scores separate winners from losers with AUC 0.76, payoffs are +1 / -1,
and there are 250 signals a year.
"""
from pathlib import Path

import matplotlib
import numpy as np
from scipy import optimize, stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

p, sep, n = 0.55, 1.0, 250
logit_p = np.log(p / (1 - p))


def calibrated(z):
    return 1 / (1 + np.exp(-(logit_p + sep * z - sep**2 / 2)))


def sharpe_at(c):
    z = optimize.brentq(lambda zz: calibrated(zz) - c, -50, 50)
    A, B = p * stats.norm.sf(z - sep), (1 - p) * stats.norm.sf(z)
    kappa = (A - B) ** 2 / (A + B)
    return np.sqrt(n * kappa / (1 - kappa))


cs = np.linspace(0.30, 0.90, 121)
sr = np.array([sharpe_at(c) for c in cs])
best = cs[np.argmax(sr)]
no_filter = np.sqrt(n) * (2 * p - 1) / (2 * np.sqrt(p * (1 - p)))

plt.rcParams.update({"font.size": 10})
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(cs, sr, color="#1f5fa8", lw=2, label="Sharpe ratio with the filter")
ax.axhline(no_filter, color="0.4", ls="--", label=f"no filter ({no_filter:.2f})")
ax.axvline(0.5, color="#2a9d8f", ls=":", lw=1.5)
ax.axvline(best, color="#b8442f", ls=":", lw=1.5)
ax.annotate("usual choice:\ntrade if > 50%", (0.5, 1.0), xytext=(0.36, 0.55), fontsize=8,
            color="#2a9d8f", arrowprops=dict(arrowstyle="->", color="#2a9d8f"))
ax.annotate(f"best: trade if > {best:.0%}\n= (1 + 2p')/4", (best, 1.0), xytext=(0.70, 0.55),
            fontsize=8, color="#b8442f", arrowprops=dict(arrowstyle="->", color="#b8442f"))
ax.annotate("too lax:\nbad trades get through", (0.31, 2.4), fontsize=8, color="0.3")
ax.annotate("too strict:\ntoo few trades", (0.80, 4.9), fontsize=8, color="0.3")
ax.set_xlim(0.3, 0.9)
ax.set_ylim(0, 7.4)
ax.set_xlabel("Threshold: only trade if the filter's win probability is above this")
ax.set_ylabel("Sharpe ratio (higher is better)")
ax.legend(loc="upper left", fontsize=8, ncol=2)
fig.tight_layout()
fig.savefig(Path(__file__).parent / "sharpe_vs_threshold.png", dpi=150)
print(f"best threshold {best:.3f}, Sharpe {sr.max():.2f}, no filter {no_filter:.2f}")
