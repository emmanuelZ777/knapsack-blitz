"""Time main.py on each synthetic batch, one fresh process per test, like the grader."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

entry = sys.argv[1]
testdir = sys.argv[2]
py = sys.argv[3]
reps = int(sys.argv[4]) if len(sys.argv) > 4 else 1
tot = 0.0
for name in sorted(os.listdir(testdir)):
    if not name.endswith(".in"):
        continue
    worst = 0.0
    for _ in range(reps):
        tmpin = tempfile.mkdtemp()
        tmpout = tempfile.mkdtemp()
        shutil.copy(os.path.join(testdir, name), tmpin)
        env = dict(os.environ, MAKEFUN_INPUT_DIR=tmpin, MAKEFUN_OUTPUT_DIR=tmpout)
        t0 = time.time()
        r = subprocess.run([py, entry], env=env, capture_output=True)
        dt = time.time() - t0
        worst = max(worst, dt)
        if r.returncode != 0:
            print(name, "FAILED rc", r.returncode, r.stderr.decode("utf-8", "replace")[-500:])
        shutil.rmtree(tmpin)
        shutil.rmtree(tmpout)
    tot += worst
    print("%-8s %7.0f ms" % (name, worst * 1000))
print("TOTAL %.0f ms" % (tot * 1000))
