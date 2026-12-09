import sys


def solve_case(items, W):
    items = [(w, v) for w, v in items if w <= W and v > 0]
    if not items:
        return 0
    n = len(items)
    tw = sum(w for w, _ in items)
    if tw <= W:
        return sum(v for _, v in items)
    tv = sum(v for _, v in items)
    if n * W <= n * tv:
        dp = [0] * (W + 1)
        for w, v in items:
            for c in range(W, w - 1, -1):
                x = dp[c - w] + v
                if x > dp[c]:
                    dp[c] = x
        return dp[W]
    dp = [0] * (tv + 1)
    INF = tw + 1
    for i in range(1, tv + 1):
        dp[i] = INF
    for w, v in items:
        for t in range(tv, v - 1, -1):
            c = dp[t - v] + w
            if c < dp[t]:
                dp[t] = c
    for t in range(tv, -1, -1):
        if dp[t] <= W:
            return t


def main():
    data = open(sys.argv[1], 'rb').read().split()
    p = 0
    T = int(data[p]); p += 1
    out = []
    for _ in range(T):
        N = int(data[p]); W = int(data[p + 1]); p += 2
        items = []
        for _ in range(N):
            items.append((int(data[p]), int(data[p + 1]))); p += 2
        out.append(str(solve_case(items, W)))
    open(sys.argv[2], 'w').write('\n'.join(out) + '\n')


main()
