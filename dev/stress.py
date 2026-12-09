"""Random stress: main.py's solve() against independent references on small cases."""
import random
import sys

sys.path.insert(0, r"F:\自动化爆米花\work\knap\repo")
import main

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


rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
bad = 0
ran = 0
for _ in range(3000):
    n = rng.choice([0, 1, 2, 3, 5, 8, 12, 20, 26, 30, 31, 40])
    kind = rng.randrange(5)
    W = rng.choice([0, 1, 5, 20, 60, 200, 1000, 10 ** 6, 10 ** 12, 10 ** 18])
    items = []
    for _ in range(n):
        if kind == 0:
            w, v = rng.randint(1, 20), rng.randint(0, 50)
        elif kind == 1:
            w, v = rng.randint(1, 10 ** 12), rng.randint(0, 10 ** 9)
        elif kind == 2:
            w, v = rng.randint(1, 10 ** 6), rng.randint(0, 3)
        elif kind == 3:
            w, v = rng.choice([1, 2, 3, 10 ** 12]), rng.randint(0, 10 ** 9)
        else:
            w, v = rng.randint(1, 40), rng.randint(0, 100)
        items.append((w, v))
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n_u = len(usable)
    totw = sum(w for w, _ in usable)
    totv = sum(v for _, v in usable)
    if totw <= W:
        want = totv
    elif n_u <= 18:
        want = ref_brute(usable, W)
    elif n_u * W <= 2000000 or W <= 200000:
        want = ref_caps(usable, W)
    elif totv <= 200000:
        want = ref_vals(usable, W)
    else:
        continue
    ran += 1
    got = main.solve(items, W)
    if got != want:
        bad += 1
        print("MISMATCH n=%d W=%d items=%s got=%d want=%d" % (n, W, items[:10], got, want))
        if bad > 8:
            break
print("done: %d checked, %d mismatches" % (ran, bad))
