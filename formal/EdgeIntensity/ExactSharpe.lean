import EdgeIntensity.Basic

/-!
# The exact Sharpe ratio (paper, Sections 2 and 3)

* `variance_no_filter`: without a filter the per-bet variance is `p(1-p)(gain-loss)²`,
  which recovers the formula of López de Prado (2018, §15.3). (Corollary 3.4)
* `kappa_le_participation`: the edge intensity never exceeds the fraction of signals
  traded. (Lemma 2.6)
* `annual_variance_formula`, `annual_variance_pos`: the variance of a year's profit is
  `ν (m₂ - (1 - ζ) μ²)` and is positive. (Theorem 3.2)
* `sharpe_sq_eq`: the squared Sharpe ratio equals `ν κ / (1 - (1 - ζ) κ)`, so it depends on
  the filter only through `κ`. (Theorem 3.2)
* `quality_strictMonoOn`: that function of `κ` is strictly increasing, so a larger `κ`
  always means a larger Sharpe ratio. (Proposition 3.5)
-/

namespace EdgeIntensity

/-- Corollary 3.4: with no filter (`A = p`, `B = 1 - p`) the variance of one bet is
`p (1 - p) (gain - loss)²`, as in López de Prado (2018). -/
theorem variance_no_filter (p gain loss : ℝ) :
    variance p (1 - p) gain loss = p * (1 - p) * (gain - loss) ^ 2 := by
  unfold variance secondMoment mean
  ring

/-- Lemma 2.6: the edge intensity is at most the participation rate `q = A + B`. -/
theorem kappa_le_participation {A B gain loss : ℝ} (hA : 0 ≤ A) (hB : 0 ≤ B)
    (hm : 0 < secondMoment A B gain loss) : kappa A B gain loss ≤ A + B := by
  unfold kappa
  rw [div_le_iff₀ hm]
  have key : (A + B) * secondMoment A B gain loss - mean A B gain loss ^ 2
      = A * B * (gain - loss) ^ 2 := by
    unfold secondMoment mean
    ring
  nlinarith [mul_nonneg (mul_nonneg hA hB) (sq_nonneg (gain - loss))]

/-- Theorem 3.2, variance step: with `ν` expected signals a year and count variance
`ζ ν`, the variance of annual profit is `ν (m₂ - (1 - ζ) μ²)`. -/
theorem annual_variance_formula (ν ζ μ m₂ : ℝ) :
    ν * (m₂ - μ ^ 2) + (ζ * ν) * μ ^ 2 = ν * (m₂ - (1 - ζ) * μ ^ 2) := by
  ring

/-- Theorem 3.2: the annual variance is strictly positive whenever a single bet is risky. -/
theorem annual_variance_pos {ν ζ μ m₂ : ℝ} (hν : 0 < ν) (hζ : 0 ≤ ζ)
    (hvar : 0 < m₂ - μ ^ 2) : 0 < ν * (m₂ - (1 - ζ) * μ ^ 2) := by
  apply mul_pos hν
  nlinarith [mul_nonneg hζ (sq_nonneg μ)]

/-- Theorem 3.2: the squared Sharpe ratio `(ν μ)² / (ν (m₂ - (1 - ζ) μ²))` equals
`ν κ / (1 - (1 - ζ) κ)` with `κ = μ² / m₂`. -/
theorem sharpe_sq_eq {ν ζ μ m₂ : ℝ} (hν : ν ≠ 0) (hm : 0 < m₂)
    (hd : m₂ - (1 - ζ) * μ ^ 2 ≠ 0) :
    (ν * μ) ^ 2 / (ν * (m₂ - (1 - ζ) * μ ^ 2))
      = ν * (μ ^ 2 / m₂) / (1 - (1 - ζ) * (μ ^ 2 / m₂)) := by
  have hm' : m₂ ≠ 0 := hm.ne'
  have hrewrite : 1 - (1 - ζ) * (μ ^ 2 / m₂) = (m₂ - (1 - ζ) * μ ^ 2) / m₂ := by
    field_simp
  rw [hrewrite, div_div_eq_mul_div]
  field_simp

/-- Proposition 3.5: `κ ↦ κ / (1 - c κ)` is strictly increasing on `[0, 1)` when `c ≤ 1`
(here `c = 1 - ζ`). So among policies with positive expected profit, a larger edge
intensity always gives a larger Sharpe ratio. -/
theorem quality_strictMonoOn {c : ℝ} (hc : c ≤ 1) :
    StrictMonoOn (fun k : ℝ => k / (1 - c * k)) (Set.Ico 0 1) := by
  have hpos : ∀ k : ℝ, 0 ≤ k → k < 1 → 0 < 1 - c * k := by
    intro k hk0 hk1
    rcases le_or_gt c 0 with h | h
    · nlinarith
    · nlinarith
  intro a ha b hb hab
  simp only [Set.mem_Ico] at ha hb
  have ha' := hpos a ha.1 ha.2
  have hb' := hpos b hb.1 hb.2
  change a / (1 - c * a) < b / (1 - c * b)
  rw [div_lt_div_iff₀ ha' hb']
  nlinarith

end EdgeIntensity
