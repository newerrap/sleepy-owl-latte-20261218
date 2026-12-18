# sleepy-owl-latte-20261218

[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/newerrap/sleepy-owl-latte-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/newerrap/sleepy-owl-latte-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

A tiny, half-asleep owl barista in a cozy morning cafe, one droopy eyelid and
ruffled feather tufts, pouring steamed milk from a small pitcher into a big
ceramic mug — and the foam has settled into a hilariously crooked, lopsided
latte-art heart.

Every pixel is drawn procedurally in pure Python 3 standard library (no
third-party packages, no fonts, no external assets, no network), then encoded
with a hand-rolled zlib+struct PNG writer. The output is deterministic:
1024x1024, well under 1 MiB.

## Run

Requires Python 3.13 (works on any modern Python 3):

```sh
python3 main.py
```

This creates the output directory if needed and writes `entry.png` to
`/output/entry.png`. Set `ENTRY_OUTPUT_DIR` to write somewhere else:

```sh
ENTRY_OUTPUT_DIR=./out python3 main.py
```
