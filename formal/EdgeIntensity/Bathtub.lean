import Mathlib

/-!
# Threshold rules are optimal: the bathtub argument (paper, Theorem 6.3)

Picture each possible bet as having a "score" `r i` (expected profit per unit of expected
squared profit) and a "cost" `v i` (its expected squared profit, which is what it adds to
risk). With a fixed risk budget, which bets should you take to collect the most expected
profit? Fill the budget with the highest-scoring bets first, like filling a bathtub from
the bottom up. Any other selection with the same budget earns no more.

This file proves that statement for a finite set of bets with probability weights `w i`
and (possibly fractional) selections `δ i ∈ [0, 1]`. The paper's Theorem 6.3 is the same
argument with sums replaced by integrals.
-/

namespace EdgeIntensity

open Finset

/-- Theorem 6.3 (finite version). Let `δs` take every bet scoring above `τ` and no bet
scoring below `τ`. If `δs` uses the same risk budget `∑ w δ v` as another selection `δ`,
then it earns at least as much expected profit `∑ w δ r v`. -/
theorem discrete_bathtub {ι : Type*} (s : Finset ι) (w v r δ δs : ι → ℝ) (τ : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i) (hv : ∀ i ∈ s, 0 ≤ v i)
    (hδ : ∀ i ∈ s, 0 ≤ δ i ∧ δ i ≤ 1)
    (hup : ∀ i ∈ s, τ < r i → δs i = 1) (hdown : ∀ i ∈ s, r i < τ → δs i = 0)
    (hbudget : ∑ i ∈ s, w i * δs i * v i = ∑ i ∈ s, w i * δ i * v i) :
    ∑ i ∈ s, w i * δ i * r i * v i ≤ ∑ i ∈ s, w i * δs i * r i * v i := by
  have key : ∀ i ∈ s, 0 ≤ w i * (δs i - δ i) * (r i - τ) * v i := by
    intro i hi
    have hwv : 0 ≤ w i * v i := mul_nonneg (hw i hi) (hv i hi)
    rcases lt_trichotomy (r i) τ with hlt | heq | hgt
    · rw [hdown i hi hlt]
      nlinarith [mul_nonneg (mul_nonneg hwv (hδ i hi).1) (sub_pos.mpr hlt).le]
    · rw [heq, sub_self, mul_zero, zero_mul]
    · rw [hup i hi hgt]
      nlinarith [mul_nonneg (mul_nonneg hwv (sub_nonneg.mpr (hδ i hi).2)) (sub_pos.mpr hgt).le]
  have hsum := Finset.sum_nonneg key
  have expand : ∑ i ∈ s, w i * (δs i - δ i) * (r i - τ) * v i
      = ∑ i ∈ s, (w i * δs i * r i * v i - w i * δ i * r i * v i)
        - τ * ∑ i ∈ s, (w i * δs i * v i - w i * δ i * v i) := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, hbudget, sub_self, mul_zero,
    sub_zero] at expand
  linarith

/-- Theorem 6.3, last step: with the same risk budget `M > 0` and at least as much
(positive) expected profit, the threshold rule has at least as large an edge intensity
`κ = μ² / M`, and therefore at least as large a Sharpe ratio. -/
theorem kappa_threshold_ge {μ μs M : ℝ} (hM : 0 < M) (hμ : 0 < μ) (hle : μ ≤ μs) :
    μ ^ 2 / M ≤ μs ^ 2 / M := by
  apply div_le_div_of_nonneg_right _ hM.le
  nlinarith

end EdgeIntensity
