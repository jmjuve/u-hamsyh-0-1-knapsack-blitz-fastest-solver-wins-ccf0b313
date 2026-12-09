"""0/1 Knapsack Blitz -- exact solver, Python 3.13 stdlib only.

Reads one batch from /input/<id>.in (the only file in /input) and writes
one answer line per case to /output/<id>.out.  When /input is absent
(local testing) it reads stdin and writes stdout instead.

Per case the solver picks the cheapest exact method for the bounds the
case meets (every case meets at least one of them):

  * all usable items fit            -> their total value (O(n))
  * n * W small                     -> DP over capacities
  * n * total-value small           -> DP over values (min weight per value)
  * n <= ~30                       -> meet in the middle
  * otherwise                       -> exact Pareto-frontier fallback

Only sound reductions run first (unusable items, value-0 items, and the
all-fit shortcut).  No pairwise dominance prune: a lighter, more
valuable item can still be taken together with the item it "beats".
All three DPs use single list
comprehensions (C-speed inner loops) instead of Python-level loops.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_weight(items, W):
    """Max value for each capacity 0..W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        add = v.__add__
        dp[w:] = [a if a >= c else c
                  for a, c in zip(dp[w:], map(add, dp))]
    return dp[W]


def dp_value(items, W, total_value):
    """Min weight achieving each value 0..total_value; answer is the
    largest value whose min weight fits in W."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        add = w.__add__
        dp[v:] = [a if a <= c else c
                  for a, c in zip(dp[v:], map(add, dp))]
    for val in range(total_value, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _subsets(items, W):
    """All (weight, value) pairs of subsets that fit in W."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def mitm(items, W):
    """Meet in the middle: enumerate both halves, prune the right half
    to its Pareto frontier, binary-search the best partner per left."""
    n = len(items)
    half = n // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def pareto(items, W):
    """Exact Pareto-frontier DP (fallback). Frontier stays sorted by
    weight with strictly increasing values."""
    front = [(0, 0)]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in front if fw + w <= W]
        merged = []
        i = j = 0
        nf = len(front)
        nc = len(cand)
        while i < nf or j < nc:
            if j >= nc or (i < nf and front[i][0] <= cand[j][0]):
                pair = front[i]
                i += 1
            else:
                pair = cand[j]
                j += 1
            if merged and merged[-1][0] == pair[0]:
                if pair[1] > merged[-1][1]:
                    merged[-1] = pair
            else:
                merged.append(pair)
        front = []
        best = -1
        for w2, v2 in merged:
            if v2 > best:
                best = v2
                front.append((w2, v2))
    return front[-1][1] if front else 0


def solve_case(raw_items, W):
    """raw_items: list of (weight, value); returns the exact optimum."""
    # Usable items only; value-0 items can never raise the answer.
    # Zero-weight items (not expected: weights >= 1) are free value.
    base = 0
    items = []
    for w, v in raw_items:
        if w > W:
            continue
        if v <= 0:
            continue
        if w == 0:
            base += v
            continue
        items.append((w, v))
    if not items:
        return base

    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return base + total_v

    # NOTE: no pairwise "dominance" prune here: in 0/1 knapsack an item
    # that is lighter and more valuable than another can still be taken
    # *together* with it (e.g. (4,40) and (6,30) with W=10 give 70),
    # so dropping the "dominated" item changes the optimum.
    n = len(items)
    total_v = 0
    for _, v in items:
        total_v += v

    # Cheapest exact method by estimated cell/subset count.
    cost_w = n * W if W <= 5_000_000 else None
    cost_v = n * total_v if total_v <= 5_000_000 else None
    cost_m = None
    if n <= 40:
        cost_m = 4 * ((1 << (n // 2)) + (1 << (n - n // 2)))

    best_cost = None
    method = None
    for cost, name in ((cost_w, 0), (cost_v, 1), (cost_m, 2)):
        if cost is not None and (best_cost is None or cost < best_cost):
            best_cost = cost
            method = name
    if method == 0:
        return base + dp_weight(items, W)
    if method == 1:
        return base + dp_value(items, W, total_v)
    if method == 2:
        return base + mitm(items, W)
    return base + pareto(items, W)


def solve_all(nums):
    """nums: flat list of ints. Returns the list of answers."""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        raw = []
        for _ in range(n):
            raw.append((nums[idx], nums[idx + 1]))
            idx += 2
        out.append(str(solve_case(raw, W)))
    return out


def main():
    in_dir = "/input"
    names = None
    if os.path.isdir(in_dir):
        try:
            names = sorted(os.listdir(in_dir))
        except OSError:
            names = None
    if names:
        name = names[0]
        in_path = os.path.join(in_dir, name)
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve_all(list(map(int, data.split())))
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", out_name), "wb") as f:
            f.write("\n".join(answers).encode())
            f.write(b"\n")
    else:
        data = os.read(0, 1 << 26)
        while True:
            chunk = os.read(0, 1 << 26)
            if not chunk:
                break
            data += chunk
        answers = solve_all(list(map(int, data.split())))
        os.write(1, ("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
