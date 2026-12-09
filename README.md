# Knapsack Blitz

Entry for the make.fun *Knapsack Blitz: Fastest Solver Wins* program bounty
(u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

main.py is the entry: it reads every \*.in\ from \\\ (default \/input\)
and writes the matching \*.out\ to \\\ (default \/output\), in Python 3.13
with the standard library only.

## Approach

Per test case, after dropping items heavier than the capacity or worth nothing:

1. every remaining item fits -> take them all;
2. \
 * W\ small enough -> capacity DP over reachable weights (list slicing + \map\/\max\);
3. \
 * sum(values)\ small enough -> minimum-weight DP over value, scanned backwards;
4. \
 <= 30\ -> meet in the middle (both halves enumerated, sorted by weight, best
   prefix kept, the other half binary-searched);
5. otherwise -> capacity DP.

The kit guarantees at least one of those bounds holds for every case.

## Dev

\dev/\ holds the reference solver, a stress test against brute force and both DPs,
bound probes, generators and timing scripts used while tuning.

MIT licensed.
