import Mathlib

/-!
# Inference from a confusion matrix (paper, Section 8)

The Sharpe ratio is estimated from a finite test sample, so it comes with an error bar.
The delta method turns the gradient of the Sharpe-ratio formula into that error bar.
These are the algebraic steps of the paper's variance formula; the limit theorem itself
(the delta method) is quoted from the literature and is not formalised here.

* `delta_quadratic_form`: the variance formula `V = q (q² - ¾η² - ¼qη²) k²`, where
  `k = (q - η²)^(-3/2)`, `q = A + B` and `η = A - B`. (Theorem 8.1)
* `delta_unfiltered`: without a filter the formula reduces to the known variance
  `1 / (1 - η²)²` of a Sharpe ratio estimated from ±1 returns. (Remark after Theorem 8.1)
* `paired_test_identity`: the identity `4p(1 - p) + (2p - 1)² = 1` used for the
  derivative of the unfiltered Sharpe ratio in the paired test. (Corollary 8.3)
-/

namespace EdgeIntensity

/-- Theorem 8.1: with gradient entries `g_A = k (q - η/2)` and `g_B = -k (q + η/2)`, the
quadratic form `A g_A² + B g_B² - (A g_A + B g_B)²` equals `k² q (q² - ¾η² - ¼qη²)`. -/
theorem delta_quadratic_form (A B k : ℝ) :
    A * (k * ((A + B) - (A - B) / 2)) ^ 2 + B * (-(k * ((A + B) + (A - B) / 2))) ^ 2
      - (A * (k * ((A + B) - (A - B) / 2)) + B * (-(k * ((A + B) + (A - B) / 2)))) ^ 2
      = k ^ 2 * ((A + B) * ((A + B) ^ 2 - 3 / 4 * (A - B) ^ 2
          - 1 / 4 * (A + B) * (A - B) ^ 2)) := by
  ring

/-- Remark after Theorem 8.1: with no filter (`q = 1`) the asymptotic variance
`q (q² - ¾η² - ¼qη²) / (q - η²)³` equals `1 / (1 - η²)²`. -/
theorem delta_unfiltered {η : ℝ} (h : 1 - η ^ 2 ≠ 0) :
    1 * (1 ^ 2 - 3 / 4 * η ^ 2 - 1 / 4 * 1 * η ^ 2) / (1 - η ^ 2) ^ 3 = 1 / (1 - η ^ 2) ^ 2 := by
  field_simp
  ring

/-- Corollary 8.3: `4p(1 - p) + (2p - 1)² = 1`. -/
theorem paired_test_identity (p : ℝ) : 4 * p * (1 - p) + (2 * p - 1) ^ 2 = 1 := by
  ring

end EdgeIntensity
