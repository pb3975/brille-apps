#!/usr/bin/env python3
"""Counts the flashes of a film, by the rule for general flashes in WCAG 2.2 and Rec. ITU-R BT.1702.

    build/film/py/bin/python film/flashes.py FILE [FROM TO]

A flash is a pair of opposite changes of the relative luminance by 0.1 or more, whose darker side is below 0.8. More than
three in one second may harm people with photosensitive epilepsy, if they fill a quarter of ten degrees of the view. Ten
degrees are 80 by 60 of the 240 by 135 pixels of this small copy. It is a careful estimate and no certified test.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

HOME = Path(__file__).resolve().parent.parent
FFMPEG = next((HOME / "build/film/py").glob("lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg-*"))
W, H, RATE = 240, 135, 60


def frames(path, start=0.0, end=None):
    cut = ["-ss", str(start)] + (["-t", str(end - start)] if end else [])
    data = subprocess.run([FFMPEG, "-v", "error", *cut, "-i", path, "-vf", f"fps={RATE},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          capture_output=True, check=True).stdout
    return np.frombuffer(data, np.uint8).reshape(-1, H, W, 3)


def light(pictures):
    table = np.arange(256) / 255
    table = np.where(table <= 0.04045, table / 12.92, ((table + 0.055) / 1.055) ** 2.4).astype(np.float32)
    return table[pictures] @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def means(L, high, wide, step=5):
    """The mean of every box of this size, one column for each box."""
    sums = np.zeros((len(L), H + 1, W + 1))
    sums[:, 1:, 1:] = L.cumsum(1, dtype=np.float64).cumsum(2)
    y, x = (v.ravel() for v in np.meshgrid(np.arange(0, H - high + 1, step), np.arange(0, W - wide + 1, step), indexing="ij"))
    return (sums[:, y + high, x + wide] - sums[:, y, x + wide] - sums[:, y + high, x] + sums[:, y, x]) / (high * wide)


def changes(S):
    """In which frames a change by 0.1 is complete, each in the other direction than the last."""
    low, high, last = S[0].copy(), S[0].copy(), np.zeros(S.shape[1], int)
    found = np.zeros(S.shape, bool)
    for i, now in enumerate(S[1:], 1):
        low, high = np.where(last <= 0, np.minimum(low, now), low), np.where(last >= 0, np.maximum(high, now), high)
        up = (last <= 0) & (now - low >= 0.1) & (low < 0.8)
        down = (last >= 0) & (high - now >= 0.1) & (now < 0.8) & ~up
        last = np.where(up, 1, np.where(down, -1, last))
        high, low = np.where(up, now, high), np.where(down, now, low)
        found[i] = up | down
    return found


def main():
    path, *cut = sys.argv[1:]
    start, end = (float(cut[0]), float(cut[1])) if cut else (0.0, None)
    L = light(frames(path, start, end))
    worst = 0
    for name, high, wide in (("a quarter of ten degrees", 30, 40), ("ten degrees", 60, 80), ("the whole frame", 135, 240)):
        total = np.cumsum(changes(means(L, high, wide)), 0)
        before = np.concatenate([np.zeros((RATE, total.shape[1]), int), total])[: len(total)]
        inside = total - before
        most = inside.max()
        worst = max(worst, most)
        at = np.unravel_index(inside.argmax(), inside.shape)[0]
        share = (inside.max(0) > 6).mean()
        print(f"{name}: at most {most / 2:.1f} flashes in a second, the one before {start + at / RATE:.2f} s; more than 3 at {share:.0%} of the places")
    print("OK" if worst <= 6 else "TOO MANY")
    return bool(worst > 6)


if __name__ == "__main__":
    sys.exit(main())
