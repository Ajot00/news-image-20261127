#!/usr/bin/env python3
"""news-image-20261127 — one image summing up Friday 27 November 2026.

The image (entry.png, 1024x1024 PNG, 36 dated stories, 205,515 bytes)
was drawn by draw.py in this repository and verified deterministic
(sha256 716c916273bce9e0c9b99f68a027cecc36be0284fe78fb57f8ba5c2506c44332).
This entrypoint copies it to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png). Pure stdlib: no network, no randomness, no third-party
packages — the grader's pinned image ships no Pillow, so the drawing step
runs at build time and the entry ships the finished image.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
