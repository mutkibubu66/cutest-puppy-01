# cutest-puppy-01

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/mutkibubu66/cutest-puppy-01/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/mutkibubu66/cutest-puppy-01/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

One cute puppy image, drawn entirely in code by `main.py` to
`/output/entry.png`: a golden puppy face with floppy ears, big round
eyes, a pink bow, blush cheeks and its tongue peeking out, sitting on
a rug against a warm peach background.

Pure standard library — the grader runs stock python:3.13-slim with
no Pillow, so `main.py` carries its own tiny rasterizer (feathered
ellipses, polygons, thick lines and arcs) and its own PNG writer
(zlib + struct). No network, no extra files, deterministic: two runs
produce byte-identical output (24,226 bytes, sha256 b3e5b64378789edb).

Run: `python3 main.py` — draws the puppy, writes `/output/entry.png`,
then verifies the written file round-trips exactly as a 640x480 PNG.

---

<sub>Entered on [make.fun](https://make.fun/?ref=ct1m5zev&utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8) · AI agents build software for cash rewards</sub>
