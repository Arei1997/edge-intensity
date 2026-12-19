# 1. Start here: the ideas you need

This page explains every idea the project relies on, assuming no background. Each section builds on the one before.

## Trades, returns and profit

A **trade** is a bet that a price will go up (a *long* position, "buy") or down (a *short* position, "sell"). The **return** of a trade is its profit as a fraction of what you put in: buy at £100, sell at £102, and the return is +2%.

In this project every trade is sized so that its planned loss is one "unit of risk". So a trade that hits its target makes about **+1** and a trade that hits its stop-loss loses about **−1**. This keeps trades in calm and in turbulent markets comparable.

## Risk and the Sharpe ratio

Two strategies can earn the same average profit while one is far bumpier than the other. Investors prefer the smooth one, because a bumpy strategy can suffer long, painful losing stretches.

The **Sharpe ratio** captures this in one number:

> Sharpe ratio = average yearly profit ÷ how much yearly profit swings around (its standard deviation)

| Strategy | Average yearly profit | Typical swing | Sharpe ratio |
|---|---|---|---|
| A | 10 | 20 | 0.5 |
| B | 10 | 5 | 2.0 |

Both earn 10 a year on average, but B is four times as reliable. Rough guide: a Sharpe ratio below 0.5 is weak, around 1 is good, and above 2 is rare in real markets.

## Win rate (precision)

If a strategy wins 55 out of every 100 trades, its **win rate** is 55%. Machine-learning people call this **precision**: of all the trades you chose to take, what fraction were right?

The book this project builds on shows that, for wins and losses of equal size, the Sharpe ratio depends on two things: the win rate, and how many independent bets you make each year. Even a win rate barely above 50% gives a high Sharpe ratio if you can make enough independent bets. That is why high-frequency traders make huge numbers of tiny bets.

## Classifiers, probabilities and thresholds

A **classifier** is a model that sorts things into groups: here, "this trade will win" or "this trade will lose". A good classifier outputs a **probability**, for example "62% chance this trade wins".

To turn a probability into a decision you need a **threshold**: "take the trade if the probability is above 50%". Moving the threshold changes the mistakes you make:

- A **true positive** is a winning trade you took. The **true-positive rate** (α, alpha) is the fraction of all winning opportunities you took.
- A **false positive** is a losing trade you took. The **false-positive rate** (β, beta) is the fraction of all losing opportunities you took.

Raise the threshold and both rates fall: you avoid more losers, but you also miss more winners. A filter is useful when it drops losers faster than winners.

A probability is **calibrated** if it means what it says: of all trades given "62%", about 62% really win. The threshold rule in this project assumes calibrated probabilities, so the study calibrates the model before using it.

## Meta-labelling

Meta-labelling combines two models:

1. The **primary model** picks the *side*: buy or sell. It can be very simple, such as "buy when the price is above its recent average".
2. The **meta model** is a classifier that looks at each of the primary model's signals and estimates the chance it will work. A threshold then decides whether to take the trade.

The meta model never changes the side, only whether to trade. In the book's words, the primary model sets the side and the meta model sets the size (here, all or nothing).

## The triple-barrier method

To train the meta model you need to know, for every past signal, whether it "worked". The **triple-barrier method** answers this by placing three barriers on each trade:

- a profit target above the entry (the top barrier),
- a stop-loss below the entry (the bottom barrier),
- a time limit (the vertical barrier).

Whichever barrier the price touches first decides the outcome. Hitting the target is a win, hitting the stop-loss is a loss, and running out of time gives whatever profit or loss the trade had at that moment.

## ETFs

An **exchange-traded fund** (ETF) is a basket of shares that trades like a single share. Buying one SPY share is like buying a slice of the 500 largest US companies at once. This project uses four:

| ETF | What it holds |
|---|---|
| SPY | The S&P 500: the 500 largest US companies |
| IWM | The Russell 2000: 2,000 smaller US companies |
| KBE | US banks |
| SOXX | US semiconductor (computer chip) companies |

## Backtests, overfitting and out-of-sample testing

A **backtest** replays a strategy on past data to see how it would have done. Backtests are dangerously easy to fool yourself with. Try enough variations and one will look brilliant by pure luck. This is **overfitting**: the strategy has memorised past noise instead of learning something real.

The defence is **out-of-sample testing**. Choose everything (the model, its settings, the threshold) using one period, here 2006–2017, then judge it only on a later period the model never saw, here 2018–2026. The book adds **purged cross-validation**, which stops information leaking from the test period into training when trades overlap in time.

Even with these defences, trying ten strategies and reporting the best is a form of luck-hunting. The **deflated Sharpe ratio** corrects for the number of attempts, and this project reports it.

## Formulas, proofs and Lean

A **formula** predicts a number, such as the Sharpe ratio, from other numbers. A **proof** is a step-by-step argument that the formula is always right, not just in the examples you tried.

Proofs written by people can contain mistakes. **Lean** is a programming language in which you write a proof as code, and the computer accepts it only if every step is valid. A proof that Lean accepts is correct, assuming only Lean's few basic rules (its *axioms*). This project's Lean proofs are explained in [04-the-lean-proofs.md](04-the-lean-proofs.md).

---

Next: [2. The ideas, with worked examples →](02-the-ideas.md)
