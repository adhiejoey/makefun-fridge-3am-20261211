# One Image: The Fridge at 3 A.M.

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/adhiejoey/makefun-fridge-3am-20261211/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/adhiejoey/makefun-fridge-3am-20261211/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

## The scene

3:00 a.m. inside the fridge. A chocolate cake with a huge scalloped
bite missing sits in the fridge bulb's spotlight, crumbs trailing
across the shelf, arms raised, eyes darting sideways — pretending it
was never touched. A giant milk bottle wearing sunglasses and a
sheriff-star label leans in and points straight at it like a security
guard who just caught the culprit. Three eggs in their carton stare
down with half-lidded jury eyes, and a carrot jabs its whole body at
the suspect. A little wall clock reads exactly 3:00. No words: the
bite, the crumbs, the pointing guard and the jury tell the joke.

## Why it reads at 300px

One focal point (the cake in a warm cone of light against the dark
blue fridge), three oversized silhouettes with thick outlines (white
milk bottle, brown cake, pale eggs), and the evidence — pale bite
scallops and dark crumbs — is drawn bigger than life. Every face
looks at the cake, so the eye lands on the culprit in under two
seconds even as a thumbnail.

## Run

Pure Python 3 standard library — hand-written rasterizer and PNG
encoder, no dependencies:

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

Output: one deterministic 1024×1024 PNG, well under 1 MiB.
