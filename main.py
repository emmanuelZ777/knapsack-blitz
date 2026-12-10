import os
from bisect import bisect_right as br
from itertools import accumulate as ac

S = 40
L = (1 << S) - 1


def parse(b, p):
    n, c, p = b[p], b[p + 1], p + 2
    e = p + 2 * n
    return [(w, v) for w, v in zip(b[p:e:2], b[p + 1:e:2]) if w <= c and v > 0], c, e


def dpc(it, c):
    t = [0] * (c + 1)
    h = c + 1
    for w, v in it:
        t[w:] = list(map(max, t[w:], [x + v for x in t[:h - w]]))
    return t[c]


def dpv(it, c, tv):
    t = [1 << 62] * (tv + 1)
    t[0] = 0
    r = 0
    for w, v in it:
        q = r + v
        t[v:q + 1] = list(map(min, t[v:q + 1], [x + w for x in t[:q + 1 - v]]))
        r = q
    while t[r] > c:
        r -= 1
    return r


def mitm(it, c):
    h = len(it) // 2
    a, b = [0], [0]
    for w, v in it[:h]:
        a += [x + (w << S) + v for x in a]
    for w, v in it[h:]:
        b += [x + (w << S) + v for x in b]
    a.sort()
    ws, vs, top = [], [], -1
    for p in a:
        v = p & L
        if v > top:
            top = v
            ws.append(p >> S)
            vs.append(v)
    b.sort()
    ans = 0
    j = len(ws) - 1
    for p in b:
        r = c - (p >> S)
        while j >= 0 and ws[j] > r:
            j -= 1
        if j < 0:
            break
        ans = max(ans, (p & L) + vs[j])
    return ans


def bb(it, c, lim=200000):
    it = sorted(it, key=lambda p: p[1] / p[0] if p[0] else 1e300, reverse=True)
    n = len(it)
    W, V = zip(*it)
    tw = [0] + list(ac(W))
    tv = [0] + list(ac(V))
    best, r = 0, c
    for w, v in it:
        if w <= r:
            r -= w
            best += v
    seen = 0
    st = [(0, 0, 0)]
    while st:
        i, u, g = st.pop()
        seen += 1
        if seen > lim:
            return
        if g > best:
            best = g
        if i >= n or g + tv[n] - tv[i] <= best:
            continue
        r = c - u
        j = br(tw, r + tw[i]) - 1
        z = g + tv[j] - tv[i]
        if j < n:
            z += (r - tw[j] + tw[i]) * V[j] // W[j]
        if z <= best:
            continue
        st.append((i + 1, u, g))
        if W[i] <= r:
            st.append((i + 1, u + W[i], g + V[i]))
    return best


def pareto(it, c, ol=1000000):
    cs, vs = [0], [0]
    work = 0
    for w, v in it:
        k = len(cs)
        work += k
        if work > ol:
            return
        nc, nv, top = [], [], -1
        i = j = 0
        while i < k or j < k:
            if j >= k or (i < k and cs[i] <= cs[j] + w):
                x, y, i = cs[i], vs[i], i + 1
            else:
                x, y, j = cs[j] + w, vs[j] + v, j + 1
            if x <= c and y > top:
                if nc and nc[-1] == x:
                    nv[-1] = y
                else:
                    nc.append(x)
                    nv.append(y)
                top = y
        cs, vs = nc, nv
    return vs[-1]


def solve(it, c):
    if not it:
        return 0
    tw, tv = sum(p[0] for p in it), sum(p[1] for p in it)
    if tw <= c:
        return tv
    n = len(it)
    ec = min(c, tw)
    k = ec + 1
    est, kind = min((n * k, 0), (n * tv, 1), (3 << ((n + 1) >> 1), 2) if n <= 36 else (1 << 62, 2))
    if est > 5000000:
        r = bb(it, c, 200000)
        if r is None:
            r = pareto(it, c)
        if r is None:
            r = bb(it, c, 2000000)
        return r if r is not None else (dpv(it, c, tv) if tv <= ec else dpc(it, ec))
    if est > 20000:
        r = bb(it, c, min(50000, est // 20))
        if r is not None:
            return r
    if kind == 0:
        return dpc(it, ec)
    if kind == 1:
        return dpv(it, c, tv)
    return mitm(it, c)


def main():
    a, b = [os.environ.get("MAKEFUN_%s_DIR" % k, "/" + k.lower()) for k in ("INPUT", "OUTPUT")]
    for f in os.listdir(a):
        if f.endswith(".in"):
            d = list(map(int, open(a + "/" + f, "rb").read().split()))
            p = 1
            o = []
            for _ in range(d[0]):
                it, c, p = parse(d, p)
                o.append(str(solve(it, c)))
            open(b + "/" + f[:-3] + ".out", "w").write("\n".join(o) + "\n")


if __name__ == "__main__": main()
