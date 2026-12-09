"""Run main.py over every example in a kit's examples/input and compare with its reference."""
import os
import shutil
import subprocess
import sys
import tempfile
import time

kit = sys.argv[1]
entry = sys.argv[2]
py = sys.argv[3]
ind = os.path.join(kit, "examples", "input")
refd = os.path.join(kit, "examples", "reference")
for name in sorted(os.listdir(ind)):
    case = name[:-3]
    tmpin = tempfile.mkdtemp()
    tmpout = tempfile.mkdtemp()
    shutil.copy(os.path.join(ind, name), tmpin)
    env = dict(os.environ, MAKEFUN_INPUT_DIR=tmpin, MAKEFUN_OUTPUT_DIR=tmpout, PYTHONHASHSEED="0")
    t0 = time.time()
    r = subprocess.run([py, entry], env=env, capture_output=True)
    dt = time.time() - t0
    want = open(os.path.join(refd, case + ".out"), "rb").read().decode().split()
    outp = os.path.join(tmpout, case + ".out")
    got = open(outp, "rb").read().decode().split() if os.path.exists(outp) else None
    ok = got == want
    print("%-12s %6.0f ms  %s  rc=%d %s" % (case, dt * 1000, "OK " if ok else "BAD", r.returncode, r.stderr.decode("utf-8","replace")[-300:] if r.stderr else ""))
    if not ok and got is not None:
        for i, (a, b) in enumerate(zip(got, want)):
            if a != b:
                print("   first diff at %d: got %s want %s" % (i, a, b))
                break
        if len(got) != len(want):
            print("   lines got %d want %d" % (len(got), len(want)))
    shutil.rmtree(tmpin)
    shutil.rmtree(tmpout)

