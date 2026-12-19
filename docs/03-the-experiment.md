# 3. The real-data experiment

The maths in this project is proved under tidy assumptions: every bet is independent, every bet either wins or loses a fixed amount, and the meta model's probabilities are perfectly calibrated. Real markets break all three. This experiment asks: **do the formulas still predict what really happens?**

The code is in [`empirical/`](../empirical/). Running `python run_study.py` from that folder reproduces every number on this page.

## The data

Daily closing prices from Yahoo Finance, January 2005 to December 2026, for four ETFs:

| ETF | What it tracks | Why include it |
|---|---|---|
| SPY | 500 largest US companies | The benchmark everyone watches |
| IWM | 2,000 smaller US companies | Smaller, more volatile companies |
| KBE | US banks | A single sector, hit hard in 2008 and in the 2023 bank failures |
| SOXX | Semiconductor makers | A fast-moving, boom-and-bust sector |

The prices are adjusted for dividends and share splits. The VIX "fear index" is also downloaded as extra information for the meta model.

## The pipeline, step by step

This follows the method of *Advances in Financial Machine Learning*.

1. **Decide when to look for a trade.** A *CUSUM filter* raises a flag whenever the price has drifted far enough (two days' worth of typical movement) since the last flag. This gives about 48 signals per fund per year.

2. **Choose a side with a simple primary model.** Two rules are tested separately:
   - *Trend:* buy if the 20-day average price is above the 50-day average, otherwise sell. ("Go with the flow.")
   - *Mean reversion:* sell if today's price is above its 20-day average, otherwise buy. ("Expect a snap-back.")

3. **Label each signal with the triple-barrier method.** The trade is entered at the *next* day's close, so no future information is used. A profit target and a stop-loss are placed two days' worth of typical movement away, with a 10-day time limit. Trading costs (2 to 8 hundredths of a percent per round trip, more for less-traded funds) are subtracted. Profit is measured in units of risk, so a clean win is about +1 and a clean loss about −1.

4. **Describe each signal with features** the meta model can use, all known at the time of the signal: recent volatility, recent price moves over several horizons, distance from the one-year high and low, the VIX level, how the overall market has moved, and which fund it is.

5. **Train the meta model.** A *random forest*, a standard machine-learning model that averages hundreds of decision trees, learns to predict whether a signal will win. Trades that overlap in time get less weight, and *purged cross-validation* keeps overlapping information out of the test folds. The model's raw scores are then calibrated into honest probabilities.

6. **Choose thresholds using 2006–2017 only:** 50%; the threshold that maximises the F1 score; the paper's rule t\* = (1 + 2p′)/4; and the threshold that directly maximises the edge intensity κ on past data.

7. **Test on 2018–2026.** The model never saw this period: 1,688 signals over 108 months. The *realised* Sharpe ratio comes from the actual month-by-month profit.

## Why this data is a tough test of the theory

| The theory assumes... | ...but in this data |
|---|---|
| Wins and losses of fixed size | 23% of trades hit the time limit, and gaps carry prices past the barriers. The average absolute payoff is 1.13 units, not 1. |
| Independent bets | Trades on the same fund overlap in time, and the four funds move together (average correlation 0.73). |
| A perfectly calibrated meta model | The model's skill is modest: AUC 0.58 to 0.60, where 0.5 is a coin toss and 1 is perfect. |
| A profitable primary model | Both simple rules *lose* money on their own after costs. |

## Results

### 1. On a single fund, the formula is almost exact

![Predicted against realised Sharpe ratio](images/pred_vs_realised.png)

Each filled dot is one fund under one rule and one threshold. The horizontal axis is what the paper's formula predicts from the trades' wins and losses; the vertical axis is what the strategy actually earned month by month. The dots sit on the diagonal line: correlation **0.997**, average error **0.025**. The formula works even though payoffs are not exactly ±1 and trades overlap.

### 2. Pooled across funds, correlation inflates risk, predictably

The hollow diamonds trade all four funds together. They sit below the line: the formula, which assumes independent bets, overstates the Sharpe ratio by about 1.5 times. The reason is that the four funds often signal on the same days and move together, so four "bets" are partly one bet.

The paper's *design effect* (Proposition 10.1) measures this. Estimated on 2006–2017 for each strategy, it was about 2.3. Dividing each 2018–2026 prediction by the square root of its own design effect gives:

| Strategy | Formula (independent bets) | Corrected with the 2006–17 design effect | Actual 2018–26 |
|---|---|---|---|
| Trend, threshold 50% | 0.59 | 0.38 | 0.37 |
| Trend, threshold (1 + 2p′)/4 | 0.54 | 0.35 | 0.34 |
| Mean reversion, threshold 50% | 0.95 | 0.62 | 0.62 |
| Mean reversion, threshold (1 + 2p′)/4 | 1.11 | 0.73 | **0.72** |

The corrected predictions are off by 0.008 on average and by 0.015 at most.

One subtlety: for the mean-reversion rule, the filter itself changed the design effect, from 1.95 when trading every signal to about 2.3 with the filter. The trades it kept were more correlated with one another than the full set of signals. The "filtering helps if and only if κ rises" rule assumes the design effect stays the same, so here it overstates the filtered Sharpe ratio by about 9%. It made no difference to the conclusion, because trading every signal lost money anyway, but it is a reason to measure the design effect for each candidate filter.

### 3. Win rate alone is not enough

The book's simple formula uses only the win rate. It overstated the filtered Sharpe ratio by up to two times compared with the full formula, and by more compared with reality. In this data, losses were slightly bigger than wins once costs and gaps are counted, and a win-rate-only formula cannot see that.

### 4. The "hidden" bet-count risk was tiny here

The shortcut formula and the exact formula differed by at most 0.004. That matches the theory: the correction only matters when each individual bet has a strong edge, and in daily fund data each bet's edge is small.

### 5. The test predicted every real improvement

![Cumulative profit](images/cumulative_pnl.png)

Grey is the primary model alone, which loses money under both rules. Green and black are the meta-labelled versions, which make money. For every filter that the paper's statistical test said would help, the real Sharpe ratio did improve, and the improvement's confidence interval excludes zero. The one filter the test did not back (mean reversion with the F1 threshold) produced essentially no improvement.

### 6. Choosing the threshold

- **The F1 score is a poor guide.** Its "best" threshold traded almost every signal, giving no improvement.
- **Directly maximising κ on past data** gave a worse result than the closed-form rule, because past payoffs are noisy.
- **The (1 + 2p′)/4 rule** chose 0.537 and 0.518. It achieved the best result overall (Sharpe ratio 0.72 for mean reversion), but its advantage over plain 50% was **not statistically significant**. With weak edges the traded win rate p′ is only about 0.56, so the rule's threshold sits just above 50%, as the theory itself predicts.

### 7. No money machine

After correcting for having tried ten configurations, the best strategy's *deflated Sharpe ratio* is 0.58, far from the 0.95 usually needed to call a result significant. This experiment validates the *accounting*, meaning the formulas that turn a filter's accuracy into risk-adjusted returns. It does not claim a profitable strategy.

## Files produced

| File | Contents |
|---|---|
| `empirical/results/policies.csv` | Pooled results for every rule and threshold |
| `empirical/results/assets.csv` | Per-fund results |
| `empirical/results/summary.json` | Model quality, thresholds, design effects, deflated Sharpe ratio |
| `empirical/results/daily_pnl.csv` | Daily profit of every strategy in the test period |

---

Next: [4. The Lean proofs →](04-the-lean-proofs.md)
