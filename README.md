# Knapsack Blitz

[![make.fun competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/emmanuelZ777/knapsack-blitz/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/emmanuelZ777/knapsack-blitz/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun *Knapsack Blitz: Fastest Solver Wins* program bounty
(u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

`main.py` is the entry: it reads every `*.in` from `MAKEFUN_INPUT_DIR`
(default `/input`) and writes the matching `*.out` to `MAKEFUN_OUTPUT_DIR`
(default `/output`), in Python 3.13 with the standard library only.

## Approach

Per test case, after dropping items heavier than the capacity or worth nothing:

1. every remaining item fits -> take them all;
2. cost-based choice among the exact methods, by estimated element operations:
   - capacity DP when `n * min(W, total weight)` is small (list slicing + `map`/`max`),
   - minimum-weight DP over value when `n * sum(values)` is small,
   - meet in the middle when `n` is small;
3. before a big table, two cheap exact passes that often shrink the instance:
   weight dominance (an item that another strictly dominates) and value
   dominance, then a Pareto frontier DP and a branch and bound with a
   fractional bound, each with a bounded budget.

The kit guarantees at least one of those bounds holds for every case, and the
method is chosen by the cheapest estimate rather than by the first one that fits.

## Dev

`dev/` holds the reference solver, random differential tests, a batch
comparison against earlier versions, generators and timing scripts used while
tuning.

MIT licensed.
