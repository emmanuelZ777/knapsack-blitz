"""0/1 knapsack, exact, any mix of the four bounds the brief promises."""
import os


def dp_caps(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            a = dp[c - w] + v
            if a > dp[c]:
                dp[c] = a
    return dp[W]


def dp_vals(items, W, totv):
    INF = 1 << 62
    dp = [INF] * (totv + 1)
    dp[0] = 0
    best = 0
    for w, v in items:
        hi = best + v
        if w:
            add = w.__add__
            dp[v:hi + 1] = list(map(min, dp[v:hi + 1], map(add, dp[:hi + 1 - v])))
        else:
            dp[v:hi + 1] = dp[:hi + 1 - v]
        best = hi
    for t in range(best, -1, -1):
        if dp[t] <= W:
            return t
    return 0


SH = 1 << 40


def gen(items):
    out = [0]
    for w, v in items:
        ew = w << 40
        out += [x + ew + v for x in out]
    return out


def mitm(items, W):
    h = len(items) >> 1
    a = gen(items[:h])
    b = gen(items[h:])
    a.sort()
    ws = []
    vs = []
    top = -1
    mask = SH - 1
    for x in a:
        v = x & mask
        if v > top:
            top = v
            ws.append(x >> 40)
            vs.append(v)
    b.sort()
    best = 0
    i = len(ws) - 1
    for x in b:
        room = W - (x >> 40)
        while i >= 0 and ws[i] > room:
            i -= 1
        if i < 0:
            break
        t = (x & mask) + vs[i]
        if t > best:
            best = t
    return best


def cap_by_weight(items, W):
    d = {}
    for w, v in items:
        lst = d.get(w)
        if lst is None:
            d[w] = [v]
        else:
            lst.append(v)
    out = []
    for w, vs in d.items():
        c = W // w
        if len(vs) > c:
            vs.sort(reverse=True)
            del vs[c:]
        out.extend([(w, v) for v in vs])
    return out


def cap_by_value(items, totv):
    d = {}
    for w, v in items:
        lst = d.get(v)
        if lst is None:
            d[v] = [w]
        else:
            lst.append(w)
    out = []
    for v, ws in d.items():
        c = totv // v
        if len(ws) > c:
            ws.sort()
            del ws[c:]
        out.extend([(w, v) for w in ws])
    return out


def bb(items, W, cap=300000):
    """Depth-first branch and bound; None if the node cap is hit."""
    items = sorted(items, key=lambda t: t[1] / t[0], reverse=True)
    ws = [w for w, _ in items]
    vs = [v for _, v in items]
    n = len(ws)
    suf = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suf[i] = suf[i + 1] + vs[i]
    # greedy incumbent: take in ratio order while it fits
    best = 0
    left = W
    for w, v in items:
        if w <= left:
            left -= w
            best += v
    nodes = 0
    stack = [(0, 0, 0)]
    while stack:
        i, w, v = stack.pop()
        nodes += 1
        if nodes > cap:
            return None
        if v > best:
            best = v
        if i >= n or v + suf[i] <= best:
            continue
        # fractional bound over the remaining items in ratio order
        room = W - w
        ub = v
        j = i
        while j < n and ws[j] <= room:
            room -= ws[j]
            ub += vs[j]
            j += 1
        if j < n:
            ub += room * vs[j] // ws[j]
        if ub <= best:
            continue
        if v + vs[i] > best and ws[i] <= W - w:
            nv = v + vs[i]
            stack.append((i + 1, w + ws[i], nv))
        stack.append((i + 1, w, v))
    return best


def frontier(items, W, max_states=200000, max_ops=3000000):
    """Exact Pareto DP over (capacity -> best value); None if it grows too big or too slow."""
    cur = {0: 0}
    ops = 0
    for w, v in items:
        ops += len(cur)
        if ops > max_ops:
            return None
        nxt = dict(cur)
        for c, val in cur.items():
            nc = c + w
            if nc <= W and val + v > nxt.get(nc, -1):
                nxt[nc] = val + v
        keep = {}
        top = -1
        for c in sorted(nxt):
            x = nxt[c]
            if x > top:
                top = x
                keep[c] = x
        cur = keep
        if len(cur) > max_states:
            return None
    return max(cur.values())


def solve(items, W):
    if not items:
        return 0
    totw = 0
    totv = 0
    maxw = 0
    for w, v in items:
        totw += w
        totv += v
        if w > maxw:
            maxw = w
    if totw <= W:
        return totv
    n = len(items)
    # element-operation estimates; the brief promises one of them fits.
    # A DP over capacities only pays off when the reachable capacities are few:
    # with W far above the total weight every capacity past totw is unreachable.
    Wc = min(W, totw)
    c_caps = n * (Wc + 1) if Wc <= 5000000 else None
    c_vals = n * totv if totv <= 5000000 else None
    c_mitm = (3 << ((n + 1) >> 1)) if n <= 36 else None
    costs = []
    if c_caps is not None:
        costs.append((c_caps, 0))
    if c_vals is not None:
        costs.append((c_vals, 1))
    if c_mitm is not None:
        costs.append((c_mitm, 2))
    if not costs:
        # nothing promised fits: Pareto frontier, branch and bound, then a table
        r = frontier(items, W)
        if r is not None:
            return r
        r = bb(items, W)
        if r is not None:
            return r
        if n * totv <= n * (Wc + 1):
            return dp_vals(items, W, totv)
        return dp_caps(items, Wc)
    kind = min(costs)[1]
    if kind == 0:
        if n > Wc:
            items = cap_by_weight(items, Wc)
        if len(items) * (Wc + 1) > 1000000:
            r = frontier(items, W)
            if r is None:
                r = bb(items, W)
            if r is not None:
                return r
        return dp_caps(items, Wc)
    if kind == 1:
        if n > totv:
            items = cap_by_value(items, totv)
        return dp_vals(items, W, totv)
    return mitm(items, W)


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(ind):
        if not name.endswith(".in"):
            continue
        nums = list(map(int, open(os.path.join(ind, name), "rb").read().split()))
        p = 0
        T = nums[p]
        p += 1
        res = []
        for _ in range(T):
            N = nums[p]
            W = nums[p + 1]
            p += 2
            q = p + 2 * N
            ws = nums[p:q:2]
            vs = nums[p + 1:q:2]
            p = q
            items = [(w, v) for w, v in zip(ws, vs) if w <= W and v > 0]
            res.append(str(solve(items, W)))
        with open(os.path.join(outd, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(res) + "\n")


if __name__ == "__main__":
    main()
