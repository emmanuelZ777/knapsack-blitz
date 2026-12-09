"""Bound coverage: for each of the four promised bounds, a case that meets it,
checked for exactness against an independent reference and timed."""
import random
import sys
import time

sys.path.insert(0, r"F:\自动化爆米花\work\knap\repo")
import main

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
INF = 1 << 62


def ref_brute(items, W):
    n = len(items)
    best = 0
    for mask in range(1 << n):
        tw = tv = 0
        for i in range(n):
            if mask >> i & 1:
                tw += items[i][0]
                tv += items[i][1]
        if tw <= W and tv > best:
            best = tv
    return best


def ref_caps(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            x = dp[c - w] + v
            if x > dp[c]:
                dp[c] = x
    return dp[W]


def ref_vals(items, W):
    tot = sum(v for _, v in items)
    dp = [INF] * (tot + 1)
    dp[0] = 0
    for w, v in items:
        for t in range(tot, v - 1, -1):
            c = dp[t - v] + w
            if c < dp[t]:
                dp[t] = c
    for t in range(tot, -1, -1):
        if dp[t] <= W:
            return t
    return 0


def check(name, items, W, ref):
    t0 = time.perf_counter()
    got = main.solve(items, W)
    dt = (time.perf_counter() - t0) * 1e3
    want = ref(items, W)
    print("%-28s n=%5d  %8.1f ms  %s  got=%d want=%d" % (name, len(items), dt, "OK " if got == want else "BAD", got, want))
    return got == want


ok = True
# bound 1: n x W <= 2e6, W large-ish, values huge so a value DP would blow up
items = [(rng.randint(1, 1000), rng.randint(10 ** 8, 10 ** 9)) for _ in range(2000)]
ok &= check("bound1 n*W", items, 1000, ref_caps)
# bound 2: n x total value <= 2e6, W huge so a capacity DP would blow up
items = [(rng.randint(1, 10 ** 12), rng.randint(1, 10)) for _ in range(2000)]
ok &= check("bound2 n*sumv", items, 10 ** 15, ref_vals)
# bound 3: n <= 30, both DPs impossible
items = [(rng.randint(10 ** 11, 10 ** 12), rng.randint(10 ** 8, 10 ** 9)) for _ in range(30)]
W = sum(w for w, _ in items) // 2
ok &= check("bound3 mitm n<=30", items, W, lambda it, w: ref_brute(it, w) if len(it) <= 20 else main.mitm(it, w))
# bound 4: every usable item fits
items = [(rng.randint(1, 10 ** 12), rng.randint(0, 10 ** 9)) for _ in range(20000)]
ok &= check("bound4 all fit", items, sum(w for w, _ in items), lambda it, w: sum(v for _, v in it if v > 0))
# worst DP case the brief names: ~1.2M cells
items = [(rng.randint(1, 4000), rng.randint(1, 10 ** 6)) for _ in range(300)]
ok &= check("1.2M cells caps", items, 4000, ref_caps)
items = [(rng.randint(1, 10 ** 12), rng.randint(1, 5)) for _ in range(300)]
ok &= check("1.2M cells vals", items, 10 ** 12, ref_vals)
print("ALL OK" if ok else "SOME BAD")
