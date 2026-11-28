#!/usr/bin/env python3
"""Verifier for news-image-20261127: counts, determinism, gate limits.

Run from the repo root:  python3 verify.py
Exits 0 only when every check passes.
"""
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw as main  # noqa: E402  (story spec lives in the drawing program)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main_check():
    errors = []

    # 1. story counts from the spec
    pictured = len(main.HEROES) + len(main.SCENES)
    also = len(main.ALSO)
    total = pictured + also
    if (pictured, also, total) != (13, 23, 36):
        errors.append("story counts pictured=%d also=%d total=%d, want 13/23/36"
                      % (pictured, also, total))
    region_total = sum(c for _, c, _ in main.REGIONS)
    if region_total != 36 or len(main.REGIONS) != 10:
        errors.append("region sum=%d over %d regions, want 36 over 10"
                      % (region_total, len(main.REGIONS)))
    if len(main.BIGNUMS) != 6:
        errors.append("bignums=%d, want 6" % len(main.BIGNUMS))
    if len(main.UTC_ITEMS) != 5:
        errors.append("utc items=%d, want 5" % len(main.UTC_ITEMS))
    if len(main.PINS) != 13:
        errors.append("map pins=%d, want 13" % len(main.PINS))
    # every pictured story numbered 1..13 exactly once
    nums = [i + 1 for i in range(len(main.HEROES))]
    nums += [s["n"] for s in main.SCENES]
    if sorted(nums) != list(range(1, 14)):
        errors.append("pictured numbers %s, want 1..13" % sorted(nums))
    also_nums = [a[0] for a in main.ALSO]
    if also_nums != list(range(14, 37)):
        errors.append("ALSO numbers %s, want 14..36" % also_nums)

    # 2. determinism: two runs, same bytes
    outs = []
    for tag in ("v1", "v2"):
        outdir = "/tmp/verify-%s" % tag
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=outdir)
        r = subprocess.run([sys.executable, "main.py"], env=env,
                           capture_output=True, text=True)
        if r.returncode != 0:
            errors.append("run %s failed: %s" % (tag, r.stderr[-500:]))
            continue
        outs.append(os.path.join(outdir, "entry.png"))
    if len(outs) == 2:
        h1, h2 = sha(outs[0]), sha(outs[1])
        if h1 != h2:
            errors.append("non-deterministic: %s != %s" % (h1, h2))
        size = os.path.getsize(outs[0])
        if size > 1048576:
            errors.append("entry.png %d bytes, over 1 MiB" % size)
        from PIL import Image
        im = Image.open(outs[0])
        if im.size != (1024, 1024):
            errors.append("size %s, want (1024, 1024)" % (im.size,))
        if im.format != "PNG":
            errors.append("format %s, want PNG" % im.format)
        print("candidate sha256:", h1)
        print("candidate bytes:", size)

    # 3. footer fits (build asserts end <= 1016)
    try:
        main.build()
    except AssertionError as e:
        errors.append(str(e))

    if errors:
        print("verify.py: FAIL")
        for e in errors:
            print(" -", e)
        return 1
    print("verify.py: PASS (36 stories, 10 regions, 6 bignums, "
          "13 pins, deterministic, 1024x1024, <=1MiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main_check())
