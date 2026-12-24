#!/usr/bin/env python3
"""sheet.py OUT.png COLUMNS[@WIDTH] MOMENT...: moments of the film side by side, each drawn by the film's program.

A moment is a second, and A:B:COUNT means so many from A to B. The sheet is about 1920 pixels wide, or WIDTH.
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from record import program

HOME = Path(__file__).resolve().parent.parent
out, columns, *times = sys.argv[1:]
wide = 1920
if columns.count("@"):
    columns, wide = columns.split("@")
columns, wide = int(columns), int(wide)
moments = []
for t in times:
    if ":" in t:
        a, b, n = t.split(":")
        moments += [float(a) + (float(b) - float(a)) * i / (int(n) - 1) for i in range(int(n))]
    else:
        moments.append(float(t))
with tempfile.TemporaryDirectory(dir=HOME / "build/film") as folder:
    def one(i):
        path = f"{folder}/{i}.png"
        done = subprocess.run([program("film"), "--still", f"{moments[i]:.4f}", "--out", path, "--scale", "1", "--over", "2", "--blur", "2"],
                              capture_output=True, text=True, cwd=HOME)
        if done.stderr or done.returncode:
            print(moments[i], done.stderr[-300:], done.returncode)
        return Image.open(path).convert("RGB")
    with ThreadPoolExecutor(14) as pool:
        pictures = list(pool.map(one, range(len(moments))))
w = min(960, wide // columns)
h = w * 9 // 16
rows = (len(moments) + columns - 1) // columns
sheet = Image.new("RGB", (columns * (w + 6), rows * (h + 6)), (120, 0, 120))
for i, p in enumerate(pictures):
    p = p.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(p).text((6, 4), f"{moments[i]:.2f}", fill=(255, 80, 255))
    sheet.paste(p, (i % columns * (w + 6), i // columns * (h + 6)))
sheet.save(out)
