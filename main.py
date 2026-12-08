# 0/1 Knapsack Blitz solver.
# Reads the single /input/<id>.in batch, writes answers to /output/<id>.out.
# Exact solver: per case picks the cheapest exact method among
#   * all items fit  -> sum of values
#   * DP over capacities (n * W small)
#   * DP over values (n * total value small)
#   * meet in the middle (n <= 30)
# Python 3.13 standard library only.

import os


def solve_case(items, W):
    # items: list of (weight, value) with weight <= W and value > 0
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cap_cost = n * W
    val_cost = n * total_v
    if cap_cost <= 2000000 and cap_cost <= val_cost:
        return dp_capacity(items, W)
    if val_cost <= 2000000:
        return dp_value(items, total_v, W)
    if n <= 30:
        return meet_in_middle(items, W)
    if cap_cost <= 2000000:
        return dp_capacity(items, W)
    return dp_value(items, total_v, W)


def meet_in_middle(items, W):
    # Split in two halves, enumerate every subset of each, Pareto-filter
    # the right half (sorted by weight, strictly increasing value), then
    # combine each left subset with the best fitting right subset.
    from bisect import bisect_right

    half = len(items) // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(pw + w, pv + v) for pw, pv in left]
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(pw + w, pv + v) for pw, pv in right]
    right = [(w, v) for w, v in right if w <= W]
    right.sort()
    rw = []
    rv = []
    best_v = -1
    for w, v in right:
        if v > best_v:
            best_v = v
            rw.append(w)
            rv.append(v)
    best = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def dp_capacity(items, W):
    # dp[c] = best value with capacity exactly c (or at most c).
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[c] = max(dp[c], dp[c-w] + v) for c >= w, computed on old dp.
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_value(items, total_v, W):
    # dp[v] = minimum weight achieving value v (INF if impossible).
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    best = 0
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            best = v
            break
    return best


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    names.sort()
    in_name = names[0]
    case_id = in_name[:-3]
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n_in = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n_in):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
        out_lines.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(out_lines))
        f.write("\n")


if __name__ == "__main__":
    main()
