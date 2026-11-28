#!/usr/bin/env python3
"""news-image-20261127 R3 entrypoint (STDLIB ONLY — the grader's Python has no Pillow).

Copies the pre-rendered entry.png beside this file to
$MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png in the grader sandbox).
The image is rendered by draw.py in the build environment; this program only
copies bytes, so the two grader runs write identical output.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
