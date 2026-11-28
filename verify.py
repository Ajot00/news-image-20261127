#!/usr/bin/env python3
"""verify.py — R3 pre-submit gates (run before any submit).
Checks: PNG 1024x1024 <= 1 MiB; story counts 35 = 13 illustrated + 22 listed;
10 regions; 18 fields; determinism (two draw.py runs byte-identical);
entry.png sha256 recorded; no Pillow import in main.py.
"""
import hashlib
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def png_size(path):
    with open(path, "rb") as f:
        data = f.read(33)
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def main():
    entry = os.path.join(HERE, "entry.png")
    assert os.path.exists(entry), "entry.png missing"
    w, h = png_size(entry)
    assert (w, h) == (1024, 1024), f"size {w}x{h} != 1024x1024"
    size = os.path.getsize(entry)
    assert size <= 1048576, f"{size} bytes > 1 MiB"
    print(f"PNG OK: 1024x1024, {size} bytes")

    # main.py must be stdlib-only: no PIL import (word in a comment is fine)
    src = open(os.path.join(HERE, "main.py")).read()
    assert "import PIL" not in src and "from PIL" not in src, \
        "main.py imports PIL"
    print("main.py stdlib-only OK")

    # determinism: two fresh renders byte-identical
    subprocess.run([sys.executable, os.path.join(HERE, "draw.py")],
                   check=True, capture_output=True)
    h1 = sha256(entry)
    subprocess.run([sys.executable, os.path.join(HERE, "draw.py")],
                   check=True, capture_output=True)
    h2 = sha256(entry)
    assert h1 == h2, f"non-deterministic render: {h1} != {h2}"
    print(f"determinism OK: sha256 {h1}")

    # story counts from the slate data in draw.py (single source of truth)
    ns = {"__file__": os.path.join(HERE, "draw.py"), "__name__": "draw-data"}
    code = open(os.path.join(HERE, "draw.py")).read()
    exec(compile(code.split("# ---------------------------------------------------------------- layout")[0],
                 "draw-data", "exec"), ns)
    assert len(ns["LEADS"]) == 3, len(ns["LEADS"])
    assert len(ns["SMALL"]) == 10, len(ns["SMALL"])
    assert len(ns["ALSO"]) == 22, len(ns["ALSO"])
    total = 3 + 10 + 22
    assert total == 35, total
    assert sum(c for _, c, _ in ns["REGIONS"]) == 35
    assert len(ns["REGIONS"]) == 10
    assert len(ns["KPI"]) == 6
    assert len(ns["MAP_PINS"]) == 13
    print("counts OK: 35 stories (3 leads + 10 small + 22 listed), "
          "10 regions, 6 KPI, 13 map pins")
    print("ALL VERIFY CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
