# 5. Limitations and FAQ

## What this project does not show

- **That any strategy makes money.** The trading rules are deliberately simple. They lose money on their own, and the meta-labelled versions are not statistically significant once you account for trying ten variants. The project tests the formulas, not a trading system.
- **That the results hold everywhere.** The real-data test uses daily prices of four US equity funds over one train/test split. Other markets, faster data or other time periods could behave differently.
- **That bets are independent.** They are not. The paper measures the effect with a design effect. For each strategy it was stable from the training years to the test years, but the filter itself changed it for the mean-reversion rule, and it might behave differently elsewhere.
- **That every proof is computer-checked.** Lean covers 31 results: the algebra, calculus and finite optimisation. The probability limit theorems and the continuous versions are proved by hand. See [04-the-lean-proofs.md](04-the-lean-proofs.md).

## Frequently asked questions

**Can I use this to make money?**
Not directly. It is a measuring tool: it tells you how much a filter *should* improve a strategy's risk-adjusted return, and whether the improvement is likely to be real. That is useful before risking money, but it is not a strategy. Nothing here is financial advice.

**What does "edge intensity" mean?**
It is κ = (average profit per signal)² ÷ (average squared profit per signal). Think of it as how much reliable profit each signal carries relative to its risk, counting skipped signals as zero. The Sharpe ratio rises exactly when κ rises.

**Why is the best threshold above 50%?**
A trade with a 52% chance of winning makes a little money on average, but it adds almost as much risk as a strong trade. Up to a point, skipping such marginal trades improves return *per unit of risk*, even though it gives up a little profit.

**Why not always use the (1 + 2p′)/4 rule, then?**
It is optimal when the meta model's probabilities are calibrated and wins and losses are of equal size. With uneven payoffs, use the general one-half rule from the paper, equation (18). When the edge is small, as in daily fund data, the rule's threshold is only just above 50%, so in practice the two often perform similarly.

**Why did the formula work for single funds but not for all four together?**
Within one fund, trades overlap only a little. Across funds, the four ETFs rise and fall together (average correlation 0.73), so four simultaneous trades behave more like one big trade. Their risk adds up faster than the independent-bet formula assumes.

**Why use Lean if the formulas were already checked by simulation?**
Simulation checks particular numbers; a proof covers *every* possible number. A Lean proof also removes the need to trust the author's reasoning, because the computer checks every step.

**Where did the data come from?**
Yahoo Finance, through the `yfinance` Python package. The raw prices are not stored in this repository; `empirical/data.py` downloads them again.

**What is the paper's relationship to the book?**
The book introduced meta-labelling (Chapter 3) and the Sharpe ratio of binary bets (Chapter 15) separately. This project joins them into one theory, corrects the natural shortcut, derives the optimal threshold and tests everything on real data.

---

[← Back to the README](../README.md)
