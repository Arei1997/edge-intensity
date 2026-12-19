import EdgeIntensity.Basic

/-!
# When does meta-labelling help? (paper, Section 5)

* `kappa_symmetric`: with equal-size wins and losses, the edge intensity is
  `κ = (A - B)² / (A + B) = q (2p' - 1)²`, where `p'` is the win rate of traded bets.
  (Lemma 2.5)
* `frontier_iff`: the improvement criterion `(x - y)² > κ₀ (x + y)` is equivalent to the
  explicit frontier `x > y + κ₀/2 + √(κ₀²/4 + 2 κ₀ y)`. (Corollary 5.2)
* `no_skill_kappa`: a filter that keeps every signal with the same probability `c`,
  whatever its quality, scales `κ` by `c`, so it can only hurt. (Corollary 5.3)
-/

namespace EdgeIntensity

/-- Lemma 2.5, symmetric case: for payoffs `±π`, `κ = (A - B)² / (A + B)`. -/
theorem kappa_symmetric {A B π : ℝ} (hπ : π ≠ 0) (hq : A + B ≠ 0) :
    kappa A B π (-π) = (A - B) ^ 2 / (A + B) := by
  unfold kappa mean secondMoment
  field_simp
  ring

/-- Lemma 2.5, symmetric case: equivalently `κ = q (2p' - 1)²` with `p' = A / q`. -/
theorem kappa_symmetric_precision {A B : ℝ} (hq : A + B ≠ 0) :
    (A - B) ^ 2 / (A + B) = (A + B) * (2 * (A / (A + B)) - 1) ^ 2 := by
  field_simp
  ring

/-- Corollary 5.2: for `y ≥ 0`, `κ₀ > 0` and `x > y`, the improvement condition
`κ₀ (x + y) < (x - y)²` holds exactly when `x` lies beyond the frontier
`y + κ₀/2 + √(κ₀²/4 + 2 κ₀ y)`. Here `x = p α` and `y = (1 - p) β`. -/
theorem frontier_iff {x y κ₀ : ℝ} (hy : 0 ≤ y) (hκ : 0 < κ₀) (hxy : y < x) :
    κ₀ * (x + y) < (x - y) ^ 2 ↔ y + κ₀ / 2 + Real.sqrt (κ₀ ^ 2 / 4 + 2 * κ₀ * y) < x := by
  set s := Real.sqrt (κ₀ ^ 2 / 4 + 2 * κ₀ * y) with hs
  have hs0 : 0 ≤ s := Real.sqrt_nonneg _
  have hs2 : s ^ 2 = κ₀ ^ 2 / 4 + 2 * κ₀ * y := Real.sq_sqrt (by positivity)
  have hse : κ₀ / 2 ≤ s := by nlinarith [mul_nonneg hκ.le hy]
  have factor : (x - y) ^ 2 - κ₀ * (x + y)
      = (x - (y + κ₀ / 2 + s)) * (x - (y + κ₀ / 2 - s)) := by
    linear_combination hs2
  have hlow : 0 < x - (y + κ₀ / 2 - s) := by linarith
  constructor
  · intro h
    rcases lt_or_ge (y + κ₀ / 2 + s) x with hgood | hbad
    · exact hgood
    · have hup : x - (y + κ₀ / 2 + s) ≤ 0 := by linarith
      nlinarith
  · intro h
    have hup : 0 < x - (y + κ₀ / 2 + s) := by linarith
    nlinarith

/-- Corollary 5.3: a filter without skill (true- and false-positive rates both `c`)
multiplies the edge intensity by `c`. -/
theorem no_skill_kappa {p c gain loss : ℝ} (hc : c ≠ 0)
    (hm : secondMoment p (1 - p) gain loss ≠ 0) :
    kappa (p * c) ((1 - p) * c) gain loss = c * kappa p (1 - p) gain loss := by
  unfold kappa at *
  unfold secondMoment mean at *
  field_simp

end EdgeIntensity
