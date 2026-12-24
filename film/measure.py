#!/usr/bin/env python3
"""Finds the round things that the camera flies through in the recorded pictures, and writes build/film/clips/places.txt.

All numbers are points of the recorded window. The film draws these things again as shapes, so that they stay sharp.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HOME = Path(__file__).resolve().parent.parent
CLIPS = HOME / "build/film/clips"


def load(name, frame):
    _, _, _, x, y, _, _, scale = (CLIPS / name / "take.txt").read_text().split()
    return np.asarray(Image.open(CLIPS / name / f"{frame:05d}.png").convert("RGB")).astype(float), float(x), float(y), float(scale)


def cover(picture, ink, ground):
    """How much of each pixel has the color `ink` and not `ground`."""
    ink, ground = np.array(ink, float), np.array(ground, float)
    way = ink - ground
    return np.clip(((picture - ground) @ way) / (way @ way), 0, 1)


def box(mask, x, y, scale, near):
    """The box of what is covered, in points, to a part of a pixel. `near` is where to look: left, top, right, bottom."""
    a, b, c, d = (round((v - o) * scale) for v, o in zip(near, (x, y, x, y)))
    part = mask[b:d, a:c]
    # The furthest pixel in each direction is covered only in part.
    across, down = part.max(0), part.max(1)
    inside = np.nonzero(across > 0.5)[0], np.nonzero(down > 0.5)[0]

    def edge(line, first, step):
        return line[first - step] if 0 <= first - step < len(line) and line[first - step] <= 0.5 else 0

    (l, r), (t, m) = (inside[0][0], inside[0][-1]), (inside[1][0], inside[1][-1])
    return ((a + l - edge(across, l, 1)) / scale + x, (b + t - edge(down, t, 1)) / scale + y,
            (a + r + 1 + edge(across, r, -1)) / scale + x, (b + m + 1 + edge(down, m, -1)) / scale + y)


def round_thing(b):
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, (b[2] - b[0] + b[3] - b[1]) / 4


def outline(name, letter):
    """The box of a letter in parts of an em, from letters.txt."""
    lines = iter((HOME / "build/film/fonts/letters.txt").read_text().splitlines())
    for line in lines:
        if line == f"glyph {name} {ord(letter)}":
            points = [tuple(map(float, p.split(","))) for p in next(lines).split()[1:]]
            xs, ys = zip(*points)
            return min(xs), min(ys), max(xs), max(ys)
    sys.exit(f"no {letter}")


out = []
g = load("gallery-close", 359)
ring = round_thing(box(cover(g[0], (63, 207, 142), (25, 28, 27)), *g[1:], (504, 212, 528, 236)))
out.append("ring %.3f %.3f %.3f" % ring)

c = load("counter", 503)
b, o = box(cover(c[0], (236, 241, 238), (17, 19, 18)), *c[1:], (148, 62, 173, 90)), outline("semibold", "0")
size = (b[3] - b[1]) / (o[3] - o[1])
out.append("zero %.3f %.3f %.3f" % (b[0] - o[0] * 28, b[3] - o[3] * 28, 28))
print("the 0 has a size of", round(size, 2))

t = load("tally-close", 359)
out.append("point %.3f %.3f %.3f" % round_thing(box(cover(t[0], (37, 125, 224), (255, 255, 255)), *t[1:], (913.05, 612.1, 921.45, 620.5))))

f = load("folio-close", 287)
b, o = box(cover(f[0], (200, 60, 54), (255, 255, 255)), *f[1:], (242, 92, 250, 105)), outline("medium", "N")
print("the N has a size of", round((b[3] - b[1]) / (o[3] - o[1]), 2))
out.append("found %.3f %.3f %.3f" % (b[0] - o[0] * 11.5, b[3] - o[3] * 11.5, 11.5))

# Pip's eyes in each frame of the close picture: the white, and in it the pupil.
_, first, end, *_ = (CLIPS / "sidewinder-close/take.txt").read_text().split()


def eyes(frame):
    s, x, y, scale = load("sidewinder-close", frame)
    row, sizes = [f"pip {frame}"], []
    for near in ((585.5, 345, 613.5, 382), (619.8, 345, 647.8, 382)):
        a, b, c, d = (round((v - q) * scale) for v, q in zip(near, (x, y, x, y)))
        part = s[b:d, a:c]
        ys, xs = np.nonzero(np.abs(part - np.array([255, 241, 194])).sum(2) < 24)
        wx, wy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
        r = (xs.max() + 1 - xs.min()) / 2
        yy, xx = np.ogrid[0:part.shape[0], 0:part.shape[1]]
        ys, xs = np.nonzero((part.sum(2) < 120) & ((xx + 0.5 - wx) ** 2 + (yy + 0.5 - wy) ** 2 < (r * 0.985) ** 2))
        px, py = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
        row += ["%.3f %.3f %.3f %.3f" % ((a + wx) / scale + x, (b + wy) / scale + y, (a + px) / scale + x, (b + py) / scale + y)]
        sizes += [round(float(v), 2) for v in (r / scale, (xs.max() + 1 - xs.min()) / scale / 2)]
    return " ".join(row), sizes


with ProcessPoolExecutor(12, get_context("fork")) as pool:
    found = list(pool.map(eyes, range(int(first), int(end))))
out += [row for row, _ in found]
print("the eyes and pupils have the radii", found[0][1], "to", found[-1][1])

(CLIPS / "places.txt").write_text("\n".join(out) + "\n")
print("\n".join(out[:5]), "\n...\n", out[-1])
