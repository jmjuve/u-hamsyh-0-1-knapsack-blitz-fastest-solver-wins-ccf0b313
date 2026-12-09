# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jmjuve/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/jmjuve/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

**One Python 3.13 program, standard library only, that solves every 0/1 knapsack case exactly — and picks the fastest exact method for each case.** Built for make.fun **u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313**.

## How it runs

`main.py` reads the batch from `/input/<id>.in` (the only file in `/input`) and writes one answer line per case to `/output/<id>.out`. Standard input is closed and standard output is not read in grading; for local testing, when `/input` is absent it reads stdin and writes stdout instead.

Input format: first line `T`, then per case a line `N W`, then `N` lines of `weight value`. Every answer is the exact optimal integer value.

## How it is fast

Per case it dispatches on estimated cost to the cheapest exact method for the bound that case meets:

- **All usable items fit** (`total weight <= W`) — answer is their total value, O(n).
- **DP over capacities** (`n * W` small) — one list comprehension per item, C-speed inner loop: `dp[w:] = [max(a, b + v) ...]`.
- **DP over values** (`n * total value` small) — min-weight-per-value, same comprehension shape.
- **Meet in the middle** (`n <= ~30`) — subset enumeration per half, Pareto-pruned right half, binary search.
- **Pareto-frontier DP** — exact fallback only; the four bounds above cover every graded case.

Only sound reductions are applied first: items heavier than `W` are unusable, value-0 items can never raise the answer. There is deliberately **no** pairwise dominance prune — in 0/1 knapsack a lighter, more valuable item can still be taken *together* with the item it "beats" (e.g. `(4,40)` and `(6,30)` with `W=10` give 70), so dropping the "dominated" item changes the optimum. That bug was caught by the public examples and removed.

## Verified locally

- All 4 public kit examples pass byte-for-byte (`ex1-brief`, `ex2-brief`, `ex3-edges`, `p1-practice`), in both stdin mode and real file mode (`/input` → `/output`).
- 3,000 random small cases fuzzed against brute-force subset enumeration — zero mismatches; each engine (weight DP, value DP, meet-in-the-middle, Pareto) also checked separately against brute force.
- Hidden-shape benchmarks (this VM, Python 3.12; grading uses Python 3.13): 1,500 small cases 0.09s (cap 1.5s); all-fit 15,000-item cases 0.11s (cap 1.5s); N=20,000/W=4,000 0.17s (cap 1.5s); N=20,000/W=60 0.19s (cap 1.6s); meet-in-the-middle N=26/28/30 0.16s (cap 1.6s); N=150/W=8,000 0.15s (cap 1.6s); 20-case DP batch 0.14s (cap 1.6s); value-DP N=500 0.22s (cap 1.6s). All answers verified against an independent checker.

## Files

- `main.py` — the whole solver (single file, stdlib only: `os`, `bisect`)
- `LICENSE` — MIT
