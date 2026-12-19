# 2. The ideas, with worked examples

This page explains the paper's results without the proofs. Each section ends with a pointer to the exact result in the [paper](../paper/meta_labeling_sharpe.pdf) and, where one exists, the Lean proof.

Throughout, a **signal** is one suggestion from the primary model. The meta model then either takes it or skips it.

## The setup in one picture

Every signal ends in one of three ways:

| Outcome | Probability | Profit |
|---|---|---|
| Taken, and wins | A | +gain |
| Taken, and loses | B | −loss |
| Skipped | 1 − A − B | 0 |

The meta model controls A and B. A strict filter makes both small, and a lax one makes both large. If the primary model wins with probability p, the meta model takes a fraction α of the winners and β of the losers, so A = p·α and B = (1 − p)·β.

## Idea 1: one number decides the Sharpe ratio

Call the profit from one signal R; it is +gain, −loss or 0. The **edge intensity** is

> κ = (average of R)² ÷ (average of R²)

**The main result:** the Sharpe ratio depends on the filter only through κ. More precisely, the Sharpe ratio equals √(signals per year) × a function of κ that always increases. So **a filter improves the Sharpe ratio exactly when it increases κ.** Nothing else about the filter matters.

**Worked example.** Wins and losses are both 1. The primary model wins 55% of the time (p = 0.55) and there are 250 signals a year.

- *No filter:* A = 0.55, B = 0.45. Average R = 0.10 and average R² = 1, so κ = 0.01. Sharpe ratio = √250 × √(0.01/0.99) ≈ **1.59**.
- *A filter that takes 80% of winners and 50% of losers:* A = 0.44, B = 0.225. Average R = 0.215 and average R² = 0.665, so κ ≈ 0.0695. Sharpe ratio ≈ √250 × √(0.0695/0.9305) ≈ **4.32**.

κ went up, so the Sharpe ratio went up.

*Paper: Theorem 3.2 and Proposition 3.5. Lean: `sharpe_sq_eq`, `quality_strictMonoOn`.*

## Idea 2: the hidden risk of not knowing how many trades you'll make

Without a filter, you trade every signal, so the number of trades is known. With a filter, the number of trades in a year depends on how many signals happen to pass, so it is random. That randomness is extra risk.

The natural shortcut takes the textbook formula and plugs in the filtered win rate and the *average* number of trades. It misses this extra risk, so it **always overstates** the Sharpe ratio. The paper gives the exact correction:

> true Sharpe ratio = shortcut Sharpe ratio ÷ √(1 + (1 − q) × φ′²)

Here q is the fraction of signals traded and φ′ is the Sharpe ratio of a single traded bet.

**Worked example.** p = 0.6, the filter takes 90% of winners and 30% of losers, 100 signals a year. The shortcut says **6.70**; the truth (checked by simulating 200,000 years) is **6.04**. The shortcut is 11% too high.

When does it matter? Only when each traded bet is individually strong (large φ′) and the filter is strict (small q). In the real-data study each bet was weak (φ′ ≈ 0.1), so the correction was tiny, about 0.3%, exactly as the formula predicts.

*Paper: Theorem 4.2. Lean: `bet_count_decomposition`, `plugin_overstatement`, `exact_sq_le_plugin_sq`, `plugin_gap_symmetric`.*

## Idea 3: when does filtering help at all?

Because only κ matters, the filter helps if and only if it raises κ. For wins and losses of equal size, that condition is:

> (fraction traded) × (2 × filtered win rate − 1)² > (2 × original win rate − 1)²

In words: the squared edge of the trades you keep, weighted by how many you keep, must beat the squared edge of trading everything.

Two consequences:

- **A filter with no skill always hurts.** If it keeps winners and losers at the same rate c, κ simply shrinks by the factor c. You make fewer trades with the same odds.
- **The shortcut can approve a useless filter.** With p = 0.55, a weak filter taking 27% of winners and 22% of losers: the shortcut says the Sharpe ratio rises from 1.59 to 1.61, but the truth is that it *falls* to 1.58.

The paper also turns the condition into a boundary line on the ROC chart, a chart of true-positive rate against false-positive rate. A filter helps only if it sits above that line.

*Paper: Theorem 5.1, Corollaries 5.2 and 5.3, Example 5.4. Lean: `frontier_iff`, `no_skill_kappa`, `kappa_symmetric`.*

## Idea 4: the best threshold, and the "one-half rule"

Suppose the meta model gives each signal a calibrated probability of winning. Which signals should you take?

**First, a threshold is always best.** You never need a complicated rule such as "take the 60–70% signals but skip the 70–80% ones". Ranking signals by probability and taking the top ones beats any other selection with the same total risk. The argument is called the *bathtub principle*: to fill a fixed-size tub with as much value as possible, start with the most valuable items.

**Second, where to put the threshold: the one-half rule.** Adding one more marginal bet is worth it exactly when

> that bet's (average profit ÷ average squared profit) > ½ × the same ratio for the bets you already take

The ½ appears because the Sharpe ratio squares the average profit, so profit counts twice as much as risk in this comparison.

For wins and losses of equal size, this becomes a clean formula:

> **Trade if the meta model's probability is above t\* = (1 + 2p′) / 4**

where p′ is the win rate of the trades you take. Since p′ is between 50% and 100%, **t\* is always between 50% and 75%**. Some consequences:

- The usual 50% threshold is never quite optimal; the best threshold is a little stricter.
- You should sometimes skip bets that would make money on average, because their extra risk outweighs their profit.
- Choosing the threshold for the best F1 score, a common machine-learning habit, can go badly wrong. In the real data it ended up trading almost every signal.

**Worked example.** In the toy example of the README chart, the trades taken at the optimum win 77.8% of the time, so t\* = (1 + 2 × 0.778) / 4 = 0.639. A brute-force search over 160,000 thresholds found the same answer, 0.63919.

*Paper: Theorems 6.3, 6.7 and 6.13, Corollaries 6.9 and 6.10. Lean: `discrete_bathtub`, `hasDerivAt_kappa_threshold`, `one_half_rule_solution`, `symmetric_threshold_iff`, `symmetric_threshold_bounds`, `score_strictMonoOn`.*

## Idea 5: is the filter really helping? A test you can run

All of the above uses true probabilities, but in practice you only have a finite track record. The paper gives the **error bar** on an estimated Sharpe ratio, and a **test of whether the filter beats no filter**. Both are computed from one table of the meta model's out-of-sample results: how many winners and losers it took and how many it skipped (its *confusion matrix*).

*Paper: Theorem 8.1 and Corollary 8.3. Lean: `delta_quadratic_form`, `delta_unfiltered`.*

## Idea 6: when bets are not independent

All the formulas above assume each signal is an independent bet. Real signals are not: four stock funds tend to rise and fall together. The paper's fix is a single number, the **design effect** (DE), which measures how much correlation inflates risk:

> real Sharpe ratio = formula Sharpe ratio ÷ √DE

With fully independent bets DE = 1. In the real-data study, DE was about 2.3 when trading all four funds together, and it can be estimated from past data.

*Paper: Proposition 10.1.*

---

Next: [3. The real-data experiment →](03-the-experiment.md)
