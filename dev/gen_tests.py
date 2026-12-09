"""Generate batches shaped like the 10 hidden tests of the brief, for local timing."""
import random
import sys
import os

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
outdir = sys.argv[2] if len(sys.argv) > 2 else "."


def case(items, W):
    return "%d %d\n" % (len(items), W) + "".join("%d %d\n" % it for it in items)


def batch(cases):
    return "%d\n" % len(cases) + "".join(cases)


def gen_items(n, wlo, whi, vlo, vhi):
    return [(rng.randint(wlo, whi), rng.randint(vlo, vhi)) for _ in range(n)]


tests = {}

# f01-ish: 16 hand-made edge cases
cs = [
    case([], 0),
    case([], 5),
    case([(1, 5), (2, 6)], 0),
    case([(4, 10), (9, 20)], 3),
    case([(8, 13), (9, 50)], 8),
    case([(2, 0), (3, 0), (1, 0)], 6),
    case([(5, 50), (3, 27), (3, 27)], 6),
    case([(3, 4)], 9),
    case([(10 ** 12, 10 ** 9), (10 ** 12 - 1, 10 ** 9 - 1)], 10 ** 18),
    case([(1, 9), (2, 8), (3, 7), (4, 6)], 5),
    case([(7, 10), (6, 9)], 6),
]
tests["f01"] = batch(cs)

# f02-ish: 1,500 small random cases
cs = []
for _ in range(1500):
    n = rng.randint(1, 12)
    cs.append(case(gen_items(n, 1, 40, 0, 100), rng.randint(0, 60)))
tests["f02"] = batch(cs)

# f03-ish: 3 cases of 15,000 items, every usable item fits
cs = []
for W in (None, 10 ** 18, 9 * 10 ** 11):
    items = gen_items(15000, 1, 10 ** 9, 0, 10 ** 9)
    if W is None:
        W = sum(w for w, _ in items)
    elif W == 9 * 10 ** 11:
        for i in range(5000):
            items[i] = (rng.randint(9 * 10 ** 11, 10 ** 12), items[i][1])
    cs.append(case(items, W))
tests["f03"] = batch(cs)

# f04-ish: N=20,000, W=4,000, only 250 items weigh <= 4,000
items = gen_items(20000, 4001, 10 ** 12, 0, 10 ** 9)
for i in range(250):
    items[i] = (rng.randint(1, 4000), rng.randint(0, 10 ** 9))
tests["f04"] = batch([case(items, 4000)])

# f05: 40 cases, 10 of each kind
cs = []
for _ in range(10):
    n = rng.randint(40, 80)
    W = rng.randint(200, 500)
    cs.append(case(gen_items(n, 1, W, 1, 10 ** 6), W))
for _ in range(10):
    n = rng.randint(40, 80)
    W = rng.randint(200, 500)
    cs.append(case(gen_items(n, 1, W, 0, 10), W))
for _ in range(10):
    n = rng.randint(12, 26)
    items = gen_items(n, 10 ** 8, 10 ** 12, 10 ** 5, 10 ** 9)
    cs.append(case(items, sum(w for w, _ in items) // 2))
for _ in range(10):
    n = rng.randint(50, 300)
    items = gen_items(n, 1, 10 ** 12, 1, 10 ** 9)
    cs.append(case(items, 10 ** 18))
tests["f05"] = batch(cs)

# f06: N = 26, 28, 30 with huge weights and values
cs = []
for n in (26, 28, 30):
    items = [(rng.randint(10 ** 11, 10 ** 12), rng.randint(10 ** 8, 10 ** 9)) for _ in range(n)]
    tot = sum(w for w, _ in items)
    cs.append(case(items, rng.randint(int(0.4 * tot), int(0.6 * tot))))
tests["f06"] = batch(cs)

# f07: N=150, W=8000, weight 1..4000, value ~ weight+800
items = []
for _ in range(150):
    w = rng.randint(1, 4000)
    items.append((w, max(0, w + 800 + rng.randint(-5, 5))))
tests["f07"] = batch([case(items, 8000)])

# f08: N=20,000, W=60
tests["f08"] = batch([case(gen_items(20000, 1, 60, 0, 10 ** 9), 60)])

# f09: 20 cases N 80..120, W 500..800
cs = []
for _ in range(20):
    n = rng.randint(80, 120)
    W = rng.randint(500, 800)
    cs.append(case(gen_items(n, 1, W // 2, 0, 10 ** 6), W))
tests["f09"] = batch(cs)

# f10: 2 cases N=500, values 1..4, weights 1e9..1e12, W 30% of total
cs = []
for _ in range(2):
    items = gen_items(500, 10 ** 9, 10 ** 12, 1, 4)
    cs.append(case(items, int(0.3 * sum(w for w, _ in items))))
tests["f10"] = batch(cs)

os.makedirs(outdir, exist_ok=True)
for k, v in tests.items():
    p = os.path.join(outdir, k + ".in")
    with open(p, "w") as f:
        f.write(v)
    print(k, len(v), "bytes")

