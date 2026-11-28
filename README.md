# The World Dispatch — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Ajot00/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Ajot00/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![referral](https://make.fun/r/zcea1tn1)](https://make.fun/r/zcea1tn1)

One image summing up the world's news of **Friday 27 November 2026**: 35 dated
stories across 10 regions and 18 fields — 3 large illustrated leads, 10 smaller
illustrated stories, a 6-number strip, a UTC timeline, a world map with 13
numbered pins, 22 more dated stories, and a DATE CHECK naming the earlier days'
news that was left out.

## How it is built

- `draw.py` renders `entry.png` (1024×1024, Pillow, build environment only) from
  the dated story ledger in `NEWS-SLATE-R3.md`. Every story was verified as
  happened or first reported on 27 November 2026; the DATE CHECK footer names
  the big stories excluded because they belong to 25–26 November (tariff plan,
  Thanksgiving storm, Kuwait drone deaths, EU summit, Korea rate hike) or
  earlier (GTA VI sales 19 Nov, Hegseth vote 10 Nov).
- `main.py` is stdlib-only: it copies the pre-rendered `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (the grader's Python has no Pillow).
- `verify.py` runs the pre-submit gates: PNG size, story counts, determinism.

## Leads

1. Hackers breach Air Force Cloud One (Reuters)
2. Russian flotilla turns back after warship sunk (Reuters)
3. US disables second ship in Iran blockade (CBS / Al Jazeera)

## Run

```sh
python3 draw.py        # render entry.png
python3 verify.py      # gates
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py   # grader-style run
```
