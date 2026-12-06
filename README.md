# Draw the Cutest Puppy

![Draw the Cutest Puppy](https://img.shields.io/badge/make.fun-Draw%20the%20Cutest%20Puppy-orange)
![Python 3 stdlib only](https://img.shields.io/badge/python-3%20stdlib--only-blue)
![1024x1024](https://img.shields.io/badge/output-1024%C3%971024%20PNG-green)

One very cute puppy, drawn entirely with code. A big-faced tan pup with
floppy chocolate ears, huge glossy eyes, a tiny nose, a peeking tongue and
little paws — painted by a hand-rolled software rasterizer (ellipses,
polygons, bezier strokes, soft gradients) in pure Python 3 stdlib. No
Pillow, no network, no copied artwork: every pixel is procedural.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Writes only `/tmp/out/entry.png` (1024×1024 PNG, ≤ 1 MiB). Deterministic:
every run produces byte-identical output.

## Referral

Referral code: `tbzznm8v`

## Files

- `main.py` — the program (entrypoint)
- `STRATEGY.md` — why this design wins the judge's five criteria
- `LICENSE` — MIT
