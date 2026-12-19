# Edge Intensity

**When does filtering trading signals make a strategy better, and how picky should the filter be?**

*By Arei Mohammed*

[![Lean proofs](https://github.com/Arei1997/edge-intensity/actions/workflows/lean.yml/badge.svg)](https://github.com/Arei1997/edge-intensity/actions/workflows/lean.yml)

This project answers that question three ways:

1. **Maths.** Exact formulas, with full proofs, written up as a [paper](paper/meta_labeling_sharpe.pdf).
2. **Real data.** A test on four US stock-market funds from 2006 to 2026.
3. **Computer-checked proofs.** 31 of the results are proved in [Lean](https://lean-lang.org), a language in which a computer checks every step of a proof.

No background in maths, machine learning or trading is needed to follow the explanation below. Each technical term is explained the first time it appears, and [docs/01-start-here.md](docs/01-start-here.md) has a full glossary.

---

## The problem, in plain English

Imagine a junior analyst who suggests trades: "buy this", "sell that". Their ideas are right only a little more than half the time. A senior reviewer then looks at each suggestion and approves only the ones they feel confident about.

In finance, this two-step setup is called **meta-labelling**. It was popularised by Marcos López de Prado's book *Advances in Financial Machine Learning* (2018). The junior analyst is the **primary model**, which decides *which way* to bet. The reviewer is the **meta model**, usually a machine-learning model, which decides *whether* to bet at all.

The reviewer faces a trade-off:

- **Too lax**, and bad trades get through.
- **Too strict**, and very few trades happen, so even a good strategy barely does anything.

How strict is "just right"? The usual answer is to approve a trade when the reviewer thinks it has a better than 50% chance of working, or to tune the reviewer for a classification score such as accuracy. But investors aren't paid in accuracy. They care about return *per unit of risk*, which the **Sharpe ratio** measures: average profit divided by how much profit swings around. A higher Sharpe ratio means smoother, more reliable gains.

This project works out, exactly, how the reviewer's strictness feeds into the Sharpe ratio.

![Sharpe ratio against the filter's threshold](docs/images/sharpe_vs_threshold.png)

*A toy example: the primary model is right 55% of the time and the meta model is fairly good. Each point on the curve is a different level of strictness. Being too lax (left) or too strict (right) both cost you, and the best level is not the usual 50%. The numbers are high because the example's filter is unusually good; the real-data results below are much more modest.*

---

## What we found

### From the maths

| Finding | In plain words |
|---|---|
| **One number decides everything.** | The filter affects the Sharpe ratio only through one quantity, the *edge intensity* κ (kappa): (average profit per signal)² ÷ (average squared profit per signal). If a change to the filter raises κ, it raises the Sharpe ratio, whatever else is going on. The project is named after it. |
| **The textbook shortcut overstates.** | When you filter, the *number* of trades in a year becomes uncertain too. The usual shortcut ignores that extra uncertainty, so it always reports a Sharpe ratio that is too high. In one example it says 6.70 when the truth is 6.04. We give the exact correction. |
| **A filter without skill always hurts.** | If the reviewer approved trades at random, the strategy would make fewer trades with no better odds, and its Sharpe ratio would fall. |
| **The best threshold is above 50%.** | With equal-sized wins and losses, the best rule is to trade when the meta model's probability is above (1 + 2p′) / 4, where p′ is the win rate of the trades you take. That always lands between 50% and 75%: stricter than the usual 50%, but never stricter than 75%. |
| **You can test it before risking money.** | A simple statistical test, computed from a table of the meta model's past hits and misses, says whether the filter is likely to help. |

### From the real data

We built the full pipeline from the book and tested it on four exchange-traded funds (ETFs, funds that trade like a single share): **SPY** (the 500 largest US companies), **IWM** (2,000 smaller US companies), **KBE** (US banks) and **SOXX** (semiconductor makers). Everything was trained on 2006–2017 and then tested on 2018–2026, data the model never saw during training.

![Predicted against realised Sharpe ratio](docs/images/pred_vs_realised.png)

- **On a single fund, the formula predicts the real Sharpe ratio almost exactly.** The dots sit on the diagonal line: correlation 0.997, average error 0.025.
- **Across all four funds together, it is too optimistic** (the hollow diamonds below the line). The four funds tend to move together, so their trades are not independent bets. We measured this effect on 2006–2017 and used it to correct the 2018–2026 prediction, which then came within 0.01 of the truth.
- **The textbook formula that uses only the win rate overstated the Sharpe ratio by up to two times,** because in real data losses were a bit bigger than wins after trading costs.
- **The statistical test called every real improvement correctly.**
- **Honest caveat:** the "best threshold" rule was not *significantly* better than the plain 50% rule on this data, because the edge in daily fund data is small, which puts the two thresholds close together. None of the strategies tested is a proven money-maker: after correcting for the fact that ten variants were tried, the best result is not statistically significant. The project tests whether the formulas describe reality, and they do. It is not a trading system.

The full story is in [docs/03-the-experiment.md](docs/03-the-experiment.md).

### Computer-checked proofs

A normal maths proof is checked by people, and people miss mistakes. [Lean](https://lean-lang.org) is a programming language for proofs: you write the argument as code, and Lean refuses to accept it unless every single step follows logically. 31 results from the paper are proved in [`formal/`](formal/), and the badge at the top of this page turns green only if all of them still check. [docs/04-the-lean-proofs.md](docs/04-the-lean-proofs.md) explains how to read them and which results are and aren't covered.

---

## What's in this repository

| Folder | What it contains |
|---|---|
| [`docs/`](docs/) | Plain-English explanations. **Start here.** |
| [`paper/`](paper/) | The full research paper (PDF and LaTeX source), with every derivation and a nomenclature that defines every symbol. |
| [`formal/`](formal/) | The Lean proofs. |
| [`empirical/`](empirical/) | Python code for the real-data study, and its results. |
| [`verification/`](verification/) | Simulation and symbolic-algebra checks of every formula in the paper. |

## Reading guide

1. [docs/01-start-here.md](docs/01-start-here.md): the ideas you need, from zero (returns, risk, the Sharpe ratio, classifiers, thresholds).
2. [docs/02-the-ideas.md](docs/02-the-ideas.md): each result explained with small worked examples.
3. [docs/03-the-experiment.md](docs/03-the-experiment.md): the real-data study, step by step.
4. [docs/04-the-lean-proofs.md](docs/04-the-lean-proofs.md): what Lean is and how the proofs map to the paper.
5. [docs/05-limitations-and-faq.md](docs/05-limitations-and-faq.md): what this does *not* show, and common questions.

## Run it yourself

**Python checks and the real-data study** (Python 3.11 or later):

```bash
pip install -r requirements.txt
python verification/verify.py            # Monte Carlo checks of every formula (a few minutes)
python verification/symbolic_checks.py   # symbolic algebra checks
cd empirical && python run_study.py      # downloads prices from Yahoo Finance, then trains and tests (a few minutes)
```

**Lean proofs** (install Lean with [elan](https://github.com/leanprover/elan) first):

```bash
cd formal
lake exe cache get              # downloads prebuilt Mathlib, Lean's maths library (several GB)
lake build                      # checks every proof
lake env lean AxiomCheck.lean   # lists the axioms each proof relies on
```

**The paper** (any LaTeX distribution, or [Tectonic](https://tectonic-typesetting.github.io)):

```bash
cd paper && tectonic meta_labeling_sharpe.tex
```

## Not financial advice

This is a research project about *measuring* trading strategies. Nothing here recommends buying or selling anything. The strategies tested are deliberately simple and are not shown to be profitable.

## Credits

Research, code, proofs and writing by Arei Mohammed.

The meta-labelling method, the triple-barrier labels and the binomial Sharpe-ratio formula come from M. López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018). The Lean proofs use [Mathlib](https://github.com/leanprover-community/mathlib4). Market data comes from Yahoo Finance and is not redistributed here.

Code is released under the [MIT License](LICENSE).
