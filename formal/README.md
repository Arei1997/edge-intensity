# Lean proofs

Machine-checked proofs of 31 results from the paper, written in [Lean 4](https://lean-lang.org) with [Mathlib](https://github.com/leanprover-community/mathlib4).

**New to Lean?** Read [docs/04-the-lean-proofs.md](../docs/04-the-lean-proofs.md) first. It explains how to read a theorem and maps every Lean result to the paper.

| File | Contents |
|---|---|
| `EdgeIntensity/Basic.lean` | Definitions: per-signal mean, second moment, variance, edge intensity κ |
| `EdgeIntensity/ExactSharpe.lean` | The exact Sharpe ratio and its dependence on κ (Section 3) |
| `EdgeIntensity/PlugIn.lean` | Bet-count risk and the plug-in overstatement (Section 4) |
| `EdgeIntensity/Improvement.lean` | When filtering helps, and the ROC frontier (Section 5) |
| `EdgeIntensity/Threshold.lean` | The one-half rule, the optimal threshold and the ROC calculus (Sections 6–7) |
| `EdgeIntensity/Bathtub.lean` | Optimality of threshold rules, finite version (Theorem 6.3) |
| `EdgeIntensity/Inference.lean` | Algebra of the delta-method variance (Section 8) |
| `AxiomCheck.lean` | Prints the axioms each theorem uses |

## Build

```bash
lake exe cache get              # prebuilt Mathlib, one-time download of several GB
lake build                      # checks all proofs
lake env lean AxiomCheck.lean   # every theorem should list only propext, Classical.choice, Quot.sound
```

Toolchain: Lean 4.37.1, Mathlib v4.37.1 (pinned in `lean-toolchain` and `lake-manifest.json`).
