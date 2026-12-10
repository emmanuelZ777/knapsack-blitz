"""Exact 0/1 knapsack, any mix of the four bounds the brief promises."""
import os
from bisect import bisect_right

SHIFT = 40
LOW = (1 << SHIFT) - 1
UNSET = 1 << 62


def parse_case(blob, pos):
    """Pull one (items, capacity) case out of the flattened input."""
    n = blob[pos]
    cap = blob[pos + 1]
    pos += 2
    stop = pos + 2 * n
    weights = blob[pos:stop:2]
    values = blob[pos + 1:stop:2]
    items = [(w, v) for w, v in zip(weights, values) if w <= cap and v > 0]
    return items, cap, stop


def best_by_capacity(items, cap):
    table = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1):
            cand = table[c - w] + v
            if cand > table[c]:
                table[c] = cand
    return table[cap]


def best_by_value(items, cap, value_sum):
    table = [UNSET] * (value_sum + 1)
    table[0] = 0
    reach = 0
    for w, v in items:
        top = reach + v
        window = table[:top + 1 - v]
        if w:
            moved = [x + w for x in window]
            table[v:top + 1] = [a if a < b else b for a, b in zip(table[v:top + 1], moved)]
        else:
            table[v:top + 1] = window
        reach = top
    for total in range(reach, -1, -1):
        if table[total] <= cap:
            return total
    return 0


def subset_sums(items):
    packed = [0]
    for w, v in items:
        step = (w << SHIFT) + v
        packed += [p + step for p in packed]
    return packed


def meet_in_middle(items, cap):
    half = len(items) // 2
    left = subset_sums(items[:half])
    right = subset_sums(items[half:])
    left.sort()
    weights = []
    values = []
    ceiling = -1
    for p in left:
        v = p & LOW
        if v > ceiling:
            ceiling = v
            weights.append(p >> SHIFT)
            values.append(v)
    right.sort()
    answer = 0
    idx = len(weights) - 1
    for p in right:
        room = cap - (p >> SHIFT)
        while idx >= 0 and weights[idx] > room:
            idx -= 1
        if idx < 0:
            break
        cand = (p & LOW) + values[idx]
        if cand > answer:
            answer = cand
    return answer


def bound_search(items, cap, node_limit=200000):
    """Depth-first branch and bound on the fractional bound; None past the node limit."""
    items = sorted(items, key=lambda p: p[1] / p[0] if p[0] else float("inf"), reverse=True)
    n = len(items)
    weights = [w for w, _ in items]
    values = [v for _, v in items]
    total_w = [0] * (n + 1)
    total_v = [0] * (n + 1)
    for i in range(n):
        total_w[i + 1] = total_w[i] + weights[i]
        total_v[i + 1] = total_v[i] + values[i]
    best = 0
    room = cap
    for w, v in items:
        if w <= room:
            room -= w
            best += v
    seen = 0
    stack = [(0, 0, 0)]
    while stack:
        i, used, gain = stack.pop()
        seen += 1
        if seen > node_limit:
            return None
        if gain > best:
            best = gain
        if i >= n or gain + total_v[n] - total_v[i] <= best:
            continue
        room = cap - used
        j = bisect_right(total_w, room + total_w[i]) - 1
        bound = gain + total_v[j] - total_v[i]
        if j < n:
            bound += (room - total_w[j] + total_w[i]) * values[j] // weights[j]
        if bound <= best:
            continue
        stack.append((i + 1, used, gain))
        if weights[i] <= room:
            stack.append((i + 1, used + weights[i], gain + values[i]))
    return best


def pareto_search(items, cap, state_limit=200000, op_limit=1000000):
    """Exact DP over the Pareto frontier; None if it grows too big or slow."""
    caps = [0]
    vals = [0]
    work = 0
    for w, v in items:
        k = len(caps)
        work += k
        if work > op_limit:
            return None
        nc = []
        nv = []
        i = j = 0
        ceiling = -1
        while i < k or j < k:
            if j >= k or (i < k and caps[i] <= caps[j] + w):
                c = caps[i]
                x = vals[i]
                i += 1
            else:
                c = caps[j] + w
                x = vals[j] + v
                j += 1
            if c <= cap and x > ceiling:
                if nc and nc[-1] == c:
                    nv[-1] = x
                else:
                    nc.append(c)
                    nv.append(x)
                ceiling = x
        caps = nc
        vals = nv
        if len(caps) > state_limit:
            return None
    return vals[-1]


def trim_copies(items, limit, by_weight):
    """A knapsack holds at most limit // w copies of a w-weight item."""
    groups = {}
    for w, v in items:
        key, other = (w, v) if by_weight else (v, w)
        groups.setdefault(key, []).append(other)
    kept = []
    for key, others in groups.items():
        if key:
            room = limit // key
            if len(others) > room:
                others.sort(reverse=by_weight)
                del others[room:]
        if by_weight:
            kept.extend((key, o) for o in others)
        else:
            kept.extend((o, key) for o in others)
    return kept


def solve(items, cap):
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= cap:
        return total_v
    n = len(items)
    eff_cap = min(cap, total_w)
    # element counts of each exact method; the brief promises one of them fits
    plans = []
    if n * (eff_cap + 1) <= 5000000:
        plans.append((n * (eff_cap + 1), 0))
    if n * total_v <= 5000000:
        plans.append((n * total_v, 1))
    if n <= 36:
        plans.append((3 << ((n + 1) >> 1), 2))
    if not plans:
        found = bound_search(items, cap, 200000)
        if found is not None:
            return found
        found = pareto_search(items, cap)
        if found is not None:
            return found
        found = bound_search(items, cap, 2000000)
        if found is not None:
            return found
        if total_v <= eff_cap:
            return best_by_value(items, cap, total_v)
        return best_by_capacity(items, eff_cap)
    plan = min(plans)[1]
    if plan == 0:
        work = trim_copies(items, eff_cap, True) if n > eff_cap else items
        if len(work) * (eff_cap + 1) > 1000000:
            found = bound_search(work, cap, 50000)
            if found is None:
                found = pareto_search(work, cap)
            if found is not None:
                return found
        return best_by_capacity(work, eff_cap)
    if plan == 1:
        work = trim_copies(items, total_v, False) if n > total_v else items
        return best_by_value(work, cap, total_v)
    return meet_in_middle(items, cap)


def main():
    source = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    sink = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(source):
        if not name.endswith(".in"):
            continue
        blob = list(map(int, open(os.path.join(source, name), "rb").read().split()))
        pos = 0
        cases = blob[pos]
        pos += 1
        answers = []
        for _ in range(cases):
            items, cap, pos = parse_case(blob, pos)
            answers.append(str(solve(items, cap)))
        with open(os.path.join(sink, name[:-3] + ".out"), "w") as fh:
            fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
