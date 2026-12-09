"""Benchmark plain-loop DP vs slice/map DP for the capacity and value formulations."""
import random
import time

rng = random.Random(1)


def caps_loop(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            x = dp[c - w] + v
            if x > dp[c]:
                dp[c] = x
    return dp[W]


def caps_slice(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        dp[w:] = list(map(max, dp[w:], [x + v for x in dp[:W + 1 - w]]))
    return dp[W]


def vals_loop(items):
    tot = sum(v for _, v in items)
    INF = 1 << 62
    dp = [INF] * (tot + 1)
    dp[0] = 0
    for w, v in items:
        for t in range(tot, v - 1, -1):
            c = dp[t - v] + w
            if c < dp[t]:
                dp[t] = c
    for t in range(tot, -1, -1):
        if dp[t] <= 0:
            return t
    return 0


def vals_slice(items, W):
    tot = sum(v for _, v in items)
    INF = 1 << 62
    dp = [INF] * (tot + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = list(map(min, dp[v:], [x + w for x in dp[:tot + 1 - v]]))
    for t in range(tot, -1, -1):
        if dp[t] <= W:
            return t
    return 0


for n, W in ((250, 4000), (150, 8000), (20000, 60), (500, 60), (1000, 2000)):
    items = [(rng.randint(1, W), rng.randint(0, 10 ** 9)) for _ in range(n)]
    t0 = time.perf_counter()
    a = caps_loop(items, W)
    t1 = time.perf_counter()
    b = caps_slice(items, W)
    t2 = time.perf_counter()
    print("caps n=%5d W=%6d loop %7.1f ms  slice %7.1f ms  same=%s" % (n, W, (t1 - t0) * 1e3, (t2 - t1) * 1e3, a == b))

for n, vmax, W in ((500, 4, 10 ** 18), (300, 1000, 10 ** 12), (100, 5000, 10 ** 12)):
    items = [(rng.randint(1, 10 ** 12), rng.randint(1, vmax)) for _ in range(n)]
    t0 = time.perf_counter()
    a = vals_slice(items, W)
    t1 = time.perf_counter()
    print("vals n=%4d vmax=%5d slice %7.1f ms ans=%d" % (n, vmax, (t1 - t0) * 1e3, a))
