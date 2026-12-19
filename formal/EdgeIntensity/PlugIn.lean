import EdgeIntensity.Basic

/-!
# The plug-in formula and bet-count risk (paper, Section 4)

Once a filter decides which signals to trade, the *number* of bets in a year becomes
random. The natural shortcut (put the filtered win rate and the expected number of bets
into the textbook formula) ignores that randomness.

* `bet_count_decomposition`: the variance of one signal's profit splits into
  "outcome risk" `q σ'²` plus "bet-count risk" `q (1 - q) μ'²`. (Theorem 4.2 (i))
* `plugin_overstatement`: multiplying the true squared Sharpe ratio by
  `1 + (1 - q) μ'² / σ'²` gives the plug-in squared Sharpe ratio. (Theorem 4.2 (ii))
* `exact_sq_le_plugin_sq`: so the plug-in formula never understates. (Theorem 4.2 (iii))
* `plugin_gap_symmetric`: the exact size of the overstatement for equal-size wins and
  losses. (Theorem 4.2 (iv))
-/

namespace EdgeIntensity

/-- Theorem 4.2 (i): with participation `q = A + B`, traded-bet mean `μ' = μ / q` and
traded-bet variance `σ'² = m₂ / q - μ'²`, the per-signal variance is
`q σ'² + q (1 - q) μ'²`. -/
theorem bet_count_decomposition {A B gain loss : ℝ} (hq : A + B ≠ 0) :
    variance A B gain loss
      = (A + B) * (secondMoment A B gain loss / (A + B) - (mean A B gain loss / (A + B)) ^ 2)
        + (A + B) * (1 - (A + B)) * (mean A B gain loss / (A + B)) ^ 2 := by
  unfold variance
  field_simp
  ring

/-- Theorem 4.2 (ii): the exact squared Sharpe ratio times `1 + (1 - q) μ'² / σ'²`
equals the plug-in squared Sharpe ratio `n q μ'² / σ'²`. -/
theorem plugin_overstatement {n q μ' σ2 : ℝ} (hn : 0 < n) (hq : 0 < q) (hq1 : q ≤ 1)
    (hσ : 0 < σ2) :
    (n * q * μ') ^ 2 / (n * q * σ2 + n * q * (1 - q) * μ' ^ 2)
        * (1 + (1 - q) * (μ' ^ 2 / σ2))
      = n * q * μ' ^ 2 / σ2 := by
  have hcount : 0 ≤ n * q * (1 - q) * μ' ^ 2 :=
    mul_nonneg (mul_nonneg (mul_nonneg hn.le hq.le) (sub_nonneg.mpr hq1)) (sq_nonneg μ')
  have hden : 0 < n * q * σ2 + n * q * (1 - q) * μ' ^ 2 := by
    have : 0 < n * q * σ2 := by positivity
    linarith
  field_simp

/-- Theorem 4.2 (iii): the exact squared Sharpe ratio is at most the plug-in one. -/
theorem exact_sq_le_plugin_sq {n q μ' σ2 : ℝ} (hn : 0 < n) (hq : 0 < q) (hq1 : q ≤ 1)
    (hσ : 0 < σ2) :
    (n * q * μ') ^ 2 / (n * q * σ2 + n * q * (1 - q) * μ' ^ 2) ≤ n * q * μ' ^ 2 / σ2 := by
  have hcount : 0 ≤ n * q * (1 - q) * μ' ^ 2 :=
    mul_nonneg (mul_nonneg (mul_nonneg hn.le hq.le) (sub_nonneg.mpr hq1)) (sq_nonneg μ')
  have hden : 0 < n * q * σ2 + n * q * (1 - q) * μ' ^ 2 := by
    have : 0 < n * q * σ2 := by positivity
    linarith
  rw [div_le_div_iff₀ hden hσ]
  have key : n * q * μ' ^ 2 * (n * q * σ2 + n * q * (1 - q) * μ' ^ 2)
      - (n * q * μ') ^ 2 * σ2 = (n * q) ^ 2 * (1 - q) * (μ' ^ 2) ^ 2 := by
    ring
  have hnn : 0 ≤ (n * q) ^ 2 * (1 - q) * (μ' ^ 2) ^ 2 :=
    mul_nonneg (mul_nonneg (sq_nonneg _) (sub_nonneg.mpr hq1)) (sq_nonneg _)
  linarith

/-- Theorem 4.2 (iv): with equal-size wins and losses, the plug-in squared Sharpe ratio
`n q η² / (4AB)` exceeds the exact one `n η² / (q - η²)` by exactly
`n η⁴ (1 - q) / (4AB (q - η²))`, where `q = A + B` and `η = A - B`. -/
theorem plugin_gap_symmetric {A B n : ℝ} (hA : 0 < A) (hB : 0 < B)
    (hv : (A + B) - (A - B) ^ 2 ≠ 0) :
    n * (A + B) * (A - B) ^ 2 / (4 * A * B) - n * (A - B) ^ 2 / ((A + B) - (A - B) ^ 2)
      = n * (A - B) ^ 4 * (1 - (A + B)) / (4 * A * B * ((A + B) - (A - B) ^ 2)) := by
  have hA' : A ≠ 0 := hA.ne'
  have hB' : B ≠ 0 := hB.ne'
  field_simp
  ring

end EdgeIntensity
