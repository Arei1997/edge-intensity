import Mathlib

/-!
# Basic definitions

Every primary signal has three possible outcomes once the meta model has decided:

* it is traded and wins, with probability `A`, paying `gain > 0`;
* it is traded and loses, with probability `B`, paying `loss < 0`;
* it is skipped, with probability `1 - A - B`, paying `0`.

In the paper, `A = p * α` and `B = (1 - p) * β`, where `p` is the primary model's
precision, `α` the meta model's true-positive rate and `β` its false-positive rate.

`mean` and `secondMoment` are the first two moments of the profit of one signal, and
`kappa` is the *edge intensity* `κ = mean² / secondMoment`. The paper's main result is
that the Sharpe ratio depends on the meta model only through `κ`.
-/

noncomputable section

namespace EdgeIntensity

/-- Expected profit of one primary signal (the paper's `μ`). -/
def mean (A B gain loss : ℝ) : ℝ := A * gain + B * loss

/-- Expected squared profit of one primary signal (the paper's `m₂`). -/
def secondMoment (A B gain loss : ℝ) : ℝ := A * gain ^ 2 + B * loss ^ 2

/-- Variance of the profit of one primary signal. -/
def variance (A B gain loss : ℝ) : ℝ :=
  secondMoment A B gain loss - mean A B gain loss ^ 2

/-- Edge intensity `κ = μ² / m₂`. -/
def kappa (A B gain loss : ℝ) : ℝ :=
  mean A B gain loss ^ 2 / secondMoment A B gain loss

/-- Expected payoff of a bet that wins with probability `c` (the paper's `m(c)`). -/
def betMean (c gain loss : ℝ) : ℝ := c * gain + (1 - c) * loss

/-- Expected squared payoff of a bet that wins with probability `c` (the paper's `v(c)`). -/
def betSecond (c gain loss : ℝ) : ℝ := c * gain ^ 2 + (1 - c) * loss ^ 2

end EdgeIntensity
