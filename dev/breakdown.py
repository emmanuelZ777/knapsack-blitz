"""Per-test compute breakdown: parse time vs solve time, inside one process."""
import os
import sys
import time

sys.path.insert(0, r"F:\自动化爆米花\work\knap\repo")
import main

d = r"F:\自动化爆米花\work\knap\synth"
for name in sorted(os.listdir(d)):
    if not name.endswith(".in"):
        continue
    raw = open(os.path.join(d, name), "rb").read()
    t0 = time.perf_counter()
    data = raw.split()
    p = 0
    T = int(data[p]); p += 1
    cases = []
    for _ in range(T):
        N = int(data[p]); W = int(data[p + 1]); p += 2
        items = []
        for _ in range(N):
            items.append((int(data[p]), int(data[p + 1]))); p += 2
        cases.append((items, W))
    t1 = time.perf_counter()
    for items, W in cases:
        main.solve(items, W)
    t2 = time.perf_counter()
    print("%-8s parse %6.1f ms  solve %7.1f ms  (%d cases)" % (name, (t1 - t0) * 1e3, (t2 - t1) * 1e3, T))
