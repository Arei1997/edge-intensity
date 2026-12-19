import EdgeIntensity.Basic

/-!
# The Sharpe-optimal threshold (paper, Sections 6 and 7)

The meta model outputs a probability `c` that a signal wins. A threshold policy trades
the signal when `c` is large enough. These results locate the best threshold.

* `betSecond_pos`, `score_strictMonoOn`: the "score" `m(c) / v(c)` of a bet (expected
  payoff per unit of expected squared payoff) rises with the win probability `c`, so
  ranking bets by `c` is the same as ranking them by score. (Lemma 6.2)
* `hasDerivAt_kappa_threshold`: the derivative of the edge intensity with respect to the
  threshold, which leads to the "one-half rule". (Theorem 6.7)
* `one_half_rule_solution`: the closed-form threshold solving the one-half rule.
  (Theorem 6.7, equation (18))
* `symmetric_threshold_iff`, `symmetric_threshold_bounds`: for equal-size wins and losses
  the rule reads `t = (1 + 2p') / 4`, which always lies between `1/2` and `3/4`.
  (Corollaries 6.9 and 6.10)
* `upper_threshold_identity`, `upper_threshold_symmetric`: the general upper bound `c̄`
  on the optimal threshold, which equals `3/4` for symmetric payoffs. (Corollary 6.10)
* `hasDerivAt_kappa_x`, `hasDerivAt_kappa_y`, `tangency_identity`, `curvature_identity`:
  the calculus behind the ROC-curve tangency and curvature conditions. (Proposition 7.1)
-/

namespace EdgeIntensity

/-- The expected squared payoff of a bet is positive for any win probability in `[0, 1]`. -/
theorem betSecond_pos {c gain loss : ℝ} (hg : 0 < gain) (hl : loss < 0) (hc0 : 0 ≤ c)
    (hc1 : c ≤ 1) : 0 < betSecond c gain loss := by
  unfold betSecond
  have hg2 : 0 < gain ^ 2 := by positivity
  have hl2 : 0 < loss ^ 2 := by nlinarith
  rcases le_total c (1 / 2) with h | h
  · nlinarith [mul_nonneg hc0 hg2.le]
  · nlinarith [mul_nonneg (sub_nonneg.mpr hc1) hl2.le]

/-- Lemma 6.2: the score `m(c) / v(c)` is strictly increasing in the win probability. -/
theorem score_strictMonoOn {gain loss : ℝ} (hg : 0 < gain) (hl : loss < 0) :
    StrictMonoOn (fun c => betMean c gain loss / betSecond c gain loss) (Set.Icc 0 1) := by
  intro a ha b hb hab
  simp only [Set.mem_Icc] at ha hb
  have hva := betSecond_pos hg hl ha.1 ha.2
  have hvb := betSecond_pos hg hl hb.1 hb.2
  change betMean a gain loss / betSecond a gain loss < betMean b gain loss / betSecond b gain loss
  rw [div_lt_div_iff₀ hva hvb]
  have key : betMean b gain loss * betSecond a gain loss
      - betMean a gain loss * betSecond b gain loss
      = (b - a) * (-(gain * loss)) * (gain - loss) := by
    unfold betMean betSecond
    ring
  have hpos : 0 < (b - a) * (-(gain * loss)) * (gain - loss) := by
    have h1 : 0 < b - a := sub_pos.mpr hab
    have h2 : 0 < -(gain * loss) := by nlinarith
    have h3 : 0 < gain - loss := by linarith
    exact mul_pos (mul_pos h1 h2) h3
  nlinarith

/-- Theorem 6.7: if `μ(t)` and `m₂(t)` (expected profit and squared profit of the bets with
win probability at least `t`) have derivatives `-m g` and `-v g`, then the edge intensity
`κ(t) = μ(t)² / m₂(t)` has derivative `-(2 g v μ / m₂) · (m / v - μ / (2 m₂))`.
Its sign is the sign of `μ/(2 m₂) - m/v`, which gives the one-half rule. -/
theorem hasDerivAt_kappa_threshold {μ m₂ : ℝ → ℝ} {t m v g : ℝ}
    (hμ : HasDerivAt μ (-(m * g)) t) (hm : HasDerivAt m₂ (-(v * g)) t)
    (hm0 : m₂ t ≠ 0) (hv : v ≠ 0) :
    HasDerivAt (fun s => μ s ^ 2 / m₂ s)
      (-(2 * g * v * μ t / m₂ t) * (m / v - μ t / (2 * m₂ t))) t := by
  have h := (hμ.pow 2).div hm hm0
  simp only [Pi.pow_apply] at h
  convert h using 1
  field_simp
  ring

/-- Theorem 6.7, equation (18): the threshold solving the one-half rule
`m(t) = λ v(t)` in closed form. -/
theorem one_half_rule_solution {gain loss lam : ℝ}
    (hd : (gain - loss) * (1 - lam * (gain + loss)) ≠ 0) :
    betMean ((lam * loss ^ 2 - loss) / ((gain - loss) * (1 - lam * (gain + loss)))) gain loss
      = lam * betSecond
          ((lam * loss ^ 2 - loss) / ((gain - loss) * (1 - lam * (gain + loss)))) gain loss := by
  set t := (lam * loss ^ 2 - loss) / ((gain - loss) * (1 - lam * (gain + loss))) with ht
  have htD : t * ((gain - loss) * (1 - lam * (gain + loss))) = lam * loss ^ 2 - loss := by
    rw [ht]
    exact div_mul_cancel₀ _ hd
  unfold betMean betSecond
  linear_combination htD

/-- Corollary 6.9: for payoffs `±π`, the one-half rule `(2t - 1)/π = (2p' - 1)/(2π)`
holds exactly when `t = (1 + 2p') / 4`. -/
theorem symmetric_threshold_iff {π t p' : ℝ} (hπ : π ≠ 0) :
    (2 * t - 1) / π = (2 * p' - 1) / (2 * π) ↔ t = (1 + 2 * p') / 4 := by
  rw [show (2 * p' - 1) / (2 * π) = ((2 * p' - 1) / 2) / π by ring, div_left_inj₀ hπ]
  constructor <;> intro h <;> linarith

/-- Corollary 6.10: if the traded win rate `p'` is between `1/2` and `1`, the optimal
threshold `(1 + 2p') / 4` is strictly between `1/2` and `3/4`. -/
theorem symmetric_threshold_bounds {p' : ℝ} (h0 : 1 / 2 < p') (h1 : p' < 1) :
    1 / 2 < (1 + 2 * p') / 4 ∧ (1 + 2 * p') / 4 < 3 / 4 := by
  constructor <;> linarith

/-- Corollary 6.10: at `c̄ = loss (loss - 2 gain) / (gain - loss)²` the score equals half
its maximum, `m(c̄) / v(c̄) = 1 / (2 gain)`. -/
theorem upper_threshold_identity {gain loss : ℝ} (hgl : gain - loss ≠ 0) :
    2 * gain * betMean (loss * (loss - 2 * gain) / (gain - loss) ^ 2) gain loss
      = betSecond (loss * (loss - 2 * gain) / (gain - loss) ^ 2) gain loss := by
  unfold betMean betSecond
  field_simp
  ring

/-- Corollary 6.10: for symmetric payoffs the upper bound `c̄` equals `3/4`. -/
theorem upper_threshold_symmetric {gain : ℝ} (hg : gain ≠ 0) :
    (-gain) * (-gain - 2 * gain) / (gain - -gain) ^ 2 = 3 / 4 := by
  field_simp
  ring

/-- Proposition 7.1: partial derivative of `κ(x, y) = (x - y)² / (x + y)` in `x`. -/
theorem hasDerivAt_kappa_x {x y : ℝ} (h : x + y ≠ 0) :
    HasDerivAt (fun x => (x - y) ^ 2 / (x + y)) ((x - y) * (x + 3 * y) / (x + y) ^ 2) x := by
  have h1 : HasDerivAt (fun x => (x - y) ^ 2) (2 * (x - y)) x := by
    convert ((hasDerivAt_id x).sub_const y).pow 2 using 1 <;>
      first | (funext z; simp) | simp
  have h2 : HasDerivAt (fun x => x + y) 1 x := (hasDerivAt_id x).add_const y
  convert h1.div h2 h using 1
  field_simp
  ring

/-- Proposition 7.1: partial derivative of `κ(x, y) = (x - y)² / (x + y)` in `y`. -/
theorem hasDerivAt_kappa_y {x y : ℝ} (h : x + y ≠ 0) :
    HasDerivAt (fun y => (x - y) ^ 2 / (x + y)) (-((x - y) * (3 * x + y)) / (x + y) ^ 2) y := by
  have h1 : HasDerivAt (fun y => (x - y) ^ 2) (-(2 * (x - y))) y := by
    convert ((hasDerivAt_id y).const_sub x).pow 2 using 1 <;>
      first | (funext z; simp) | simp
  have h2 : HasDerivAt (fun y => x + y) 1 y := (hasDerivAt_id y).const_add x
  convert h1.div h2 h using 1
  field_simp
  ring

/-- Proposition 7.1 (i): the tangency slope `(3x + y)/(x + 3y)` equals
`(1 + 2p')/(3 - 2p')` with `p' = x / (x + y)`. -/
theorem tangency_identity {x y : ℝ} (h1 : x + y ≠ 0) (h2 : x + 3 * y ≠ 0) :
    (3 * x + y) / (x + 3 * y) = (1 + 2 * (x / (x + y))) / (3 - 2 * (x / (x + y))) := by
  have h3 : 3 - 2 * (x / (x + y)) = (x + 3 * y) / (x + y) := by
    field_simp
    ring
  rw [h3]
  field_simp
  ring

/-- Proposition 7.1 (ii): at a critical point, `p²α'² - (1 - p)²` equals
`8 (1 - p)² (x - y)(x + y) / (x + 3y)²`, which fixes the curvature condition. -/
theorem curvature_identity {p a' x y : ℝ} (h2 : x + 3 * y ≠ 0)
    (hcrit : p * a' = (1 - p) * (3 * x + y) / (x + 3 * y)) :
    p ^ 2 * a' ^ 2 - (1 - p) ^ 2
      = 8 * (1 - p) ^ 2 * (x - y) * (x + y) / (x + 3 * y) ^ 2 := by
  have hsq : p ^ 2 * a' ^ 2 = ((1 - p) * (3 * x + y) / (x + 3 * y)) ^ 2 := by
    rw [← hcrit]
    ring
  rw [hsq]
  field_simp
  ring

end EdgeIntensity
