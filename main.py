"""0/1 knapsack, exact, any mix of the four bounds the brief promises."""
import os
import sys


def dp_caps(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = list(map(max, dp[w:], [x + v for x in dp[:W + 1 - w]]))
    return dp[W]


def dp_vals(items, W, tot):
    INF = 1 << 62
    dp = [INF] * (tot + 1)
    dp[0] = 0
    best = 0
    for w, v in items:
        if v == 0:
            continue
        lim = best
        best = lim + v
        for t in range(best, v - 1, -1):
            c = dp[t - v]
            if c == INF:
                continue
            c += w
            if c < dp[t]:
                dp[t] = c
    for t in range(best, -1, -1):
        if dp[t] <= W:
            return t
    return 0


def mitm(items, W):
    h = len(items) // 2
    a = gen(items[:h])
    b = gen(items[h:])
    a.sort()
    ws = []
    vs = []
    top = -1
    for w, v in a:
        if v > top:
            top = v
            ws.append(w)
            vs.append(v)
    best = 0
    import bisect
    for w, v in b:
        room = W - w
        if room < 0:
            continue
        i = bisect.bisect_right(ws, room) - 1
        if i >= 0:
            x = v + vs[i]
            if x > best:
                best = x
    return best


def gen(items):
    out = [(0, 0)]
    for w, v in items:
        out += [(pw + w, pv + v) for pw, pv in out]
    return out


def solve(items, W):
    items = [(w, v) for w, v in items if w <= W and v > 0]
    if not items:
        return 0
    n = len(items)
    totw = sum(w for w, _ in items)
    if totw <= W:
        return sum(v for _, v in items)
    totv = sum(v for _, v in items)
    if n * W <= 2000000 or n * W <= n * totv:
        return dp_caps(items, W)
    if n * totv <= 2000000:
        return dp_vals(items, W, totv)
    # neither DP fits the promises: meet in the middle is the exact option for n <= 30
    if n <= 30:
        return mitm(items, W)
    return dp_caps(items, W)


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(ind):
        if not name.endswith(".in"):
            continue
        data = open(os.path.join(ind, name), "rb").read().split()
        p = 0
        T = int(data[p])
        p += 1
        res = []
        for _ in range(T):
            N = int(data[p])
            W = int(data[p + 1])
            p += 2
            items = []
            for _ in range(N):
                items.append((int(data[p]), int(data[p + 1])))
                p += 2
            res.append(str(solve(items, W)))
        with open(os.path.join(outd, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(res) + "\n")


if __name__ == "__main__":
    main()

