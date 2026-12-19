# 4. The Lean proofs

## What Lean is, and why use it

A maths proof is a chain of steps, each following from the ones before. Normally people check that chain, and people miss mistakes. Published papers contain errors more often than you might think.

[Lean](https://lean-lang.org) is a programming language for proofs. You state a theorem as code and write its proof as code. Lean **refuses to accept the proof unless every step follows** from Lean's basic logical rules. If the file builds, the theorem is true. No trust in the author is needed.

Lean comes with [Mathlib](https://github.com/leanprover-community/mathlib4), a large shared library of already-proved mathematics (algebra, real numbers, calculus and much more). The proofs here build on it.

## How to read one theorem

Here is the result that the best threshold always lies between 50% and 75% (Corollary 6.10 in the paper):

```lean
theorem symmetric_threshold_bounds {p' : ℝ} (h0 : 1 / 2 < p') (h1 : p' < 1) :
    1 / 2 < (1 + 2 * p') / 4 ∧ (1 + 2 * p') / 4 < 3 / 4 := by
  constructor <;> linarith
```

Line by line:

- `theorem symmetric_threshold_bounds` names the result.
- `{p' : ℝ}` says p′ is a real number (ℝ means the real numbers).
- `(h0 : 1 / 2 < p') (h1 : p' < 1)` are the **assumptions**: the traded win rate p′ is between ½ and 1. `h0` and `h1` are just labels.
- After the colon comes the **claim**: (1 + 2p′)/4 is above ½ **and** (`∧`) below ¾.
- After `:= by` comes the **proof**. `constructor` splits the "and" into two separate goals, and `linarith` (linear arithmetic) proves each from the assumptions.

A harder example is the improvement frontier (Corollary 5.2), which needs facts about square roots:

```lean
theorem frontier_iff {x y κ₀ : ℝ} (hy : 0 ≤ y) (hκ : 0 < κ₀) (hxy : y < x) :
    κ₀ * (x + y) < (x - y) ^ 2 ↔ y + κ₀ / 2 + Real.sqrt (κ₀ ^ 2 / 4 + 2 * κ₀ * y) < x
```

It says that the condition "filtering helps", `κ₀ (x + y) < (x − y)²`, holds **if and only if** (`↔`) the true-positive side `x` lies beyond an explicit boundary. The proof factorises a quadratic and reasons about the sign of each factor; see `formal/EdgeIntensity/Improvement.lean`.

## What is proved

31 theorems in 6 files, all built against Mathlib with no gaps.

| Lean theorem | Paper | What it says in plain words |
|---|---|---|
| `variance_no_filter` | Cor. 3.4 | Without a filter, the formulas reduce to the textbook ones. |
| `kappa_le_participation` | Lemma 2.6 | The edge intensity can never exceed the fraction of signals traded. |
| `annual_variance_formula`, `annual_variance_pos` | Thm. 3.2 | The yearly risk formula, and that it is always positive. |
| `sharpe_sq_eq` | Thm. 3.2 | The Sharpe ratio depends on the filter only through κ. |
| `quality_strictMonoOn` | Prop. 3.5 | A larger κ always gives a larger Sharpe ratio. |
| `bet_count_decomposition` | Thm. 4.2 (i) | Risk = outcome risk + the risk of not knowing how many trades you will make. |
| `plugin_overstatement`, `exact_sq_le_plugin_sq` | Thm. 4.2 (ii, iii) | The exact size of the shortcut's overstatement, and that it never understates. |
| `plugin_gap_symmetric` | Thm. 4.2 (iv) | A closed form for that gap with equal-size wins and losses. |
| `kappa_symmetric`, `kappa_symmetric_precision` | Lemma 2.5 | κ in terms of how many winners and losers are traded. |
| `frontier_iff` | Cor. 5.2 | The explicit boundary that a filter must beat to help. |
| `no_skill_kappa` | Cor. 5.3 | A filter without skill shrinks κ, so it can only hurt. |
| `betSecond_pos`, `score_strictMonoOn` | Lemma 6.2 | Ranking bets by win probability is the same as ranking them by value per unit of risk. |
| `discrete_bathtub`, `kappa_threshold_ge` | Thm. 6.3 | For a fixed risk budget, taking the best-ranked bets first beats any other selection (finite version). |
| `hasDerivAt_kappa_threshold` | Thm. 6.7 | The derivative of κ with respect to the threshold, which gives the one-half rule. This is a real calculus statement. |
| `one_half_rule_solution` | Thm. 6.7 | The threshold formula solves the one-half rule. |
| `symmetric_threshold_iff` | Cor. 6.9 | For equal-size wins and losses the rule is exactly t\* = (1 + 2p′)/4. |
| `symmetric_threshold_bounds` | Cor. 6.10 | That threshold lies between 50% and 75%. |
| `upper_threshold_identity`, `upper_threshold_symmetric` | Cor. 6.10 | The general upper limit on the best threshold, which is ¾ for equal-size payoffs. |
| `hasDerivAt_kappa_x`, `hasDerivAt_kappa_y` | Prop. 7.1 | The slopes of κ in ROC space, proved with calculus. |
| `tangency_identity`, `curvature_identity` | Prop. 7.1 | The algebra behind the ROC tangency and curvature conditions. |
| `delta_quadratic_form`, `delta_unfiltered` | Thm. 8.1, Rem. 8.2 | The variance formula for the estimated Sharpe ratio, and its known special case. |
| `paired_test_identity` | Cor. 8.3 | An identity used in the paired test. |

## What is *not* proved in Lean

Being clear about this matters. These parts of the paper are proved by hand and checked by simulation, but not in Lean:

- **Probability arguments about random sums**, such as the variance of a sum with a random number of terms (Lemma 3.1) and the conditioning argument in Theorem 4.2 (i). Lean checks the *algebra* those arguments reduce to, not the probability theory around them.
- **The continuous version of the bathtub theorem** (Theorem 6.3 with integrals). Lean proves the finite version, with sums over a finite set of bets.
- **The uniqueness theorem and the single-crossing lemma** (Theorem 6.13, Lemma 6.12), which need more real analysis.
- **The limit theorem behind the error bars** (the delta method in Theorem 8.1). Lean proves the algebra of the variance formula; the limit theorem is quoted from the statistics literature.

Each of these would be a natural extension.

## Check the proofs yourself

```bash
# 1. Install Lean's version manager: https://github.com/leanprover/elan
cd formal
lake exe cache get              # download prebuilt Mathlib (several GB, one time)
lake build                      # check every proof; prints "Build completed successfully"
lake env lean AxiomCheck.lean   # list the axioms each theorem relies on
```

`AxiomCheck.lean` should report that every theorem depends only on `[propext, Classical.choice, Quot.sound]`, Lean's three standard axioms. If any proof had been skipped with the placeholder `sorry`, the axiom `sorryAx` would appear instead. The GitHub workflow in `.github/workflows/lean.yml` runs both checks on every push and shows the result as the badge on the README.

---

Next: [5. Limitations and FAQ →](05-limitations-and-faq.md)
