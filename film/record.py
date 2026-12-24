#!/usr/bin/env python3
"""Records the real apps, frame by frame, with a pointer that moves as a hand does.

A take is a script for `--script`. Its clock is simulated, so each frame is exactly 1/60 s after the last, and a long
take can be split: every process runs all of it, and saves only its own frames.
"""
import math
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
CLIPS = HOME / "build/film/clips"
RATE = 60
# The programs: `brille/tools/build.sh --o3` puts them into build/o3, and FILM_PROVED=1 takes the proved ones that Bazel made.
PROVED = os.environ.get("FILM_PROVED") == "1"


def program(name):
    if PROVED:
        return next(p for p in (HOME / "bazel-bin" / f / name / name for f in (".", "film", "external/brille+/examples")) if p.exists())
    return HOME / "build/o3" / name


def smooth(u):
    """Starts and stops gently, and is quickest a little before the middle."""
    u = min(max(u, 0.0), 1.0) ** 0.85
    return u * u * u * (u * (u * 6 - 15) + 10)


class Take:
    def __init__(self, name, app, size, scale=4, scene=None, theme="dark", files=(), start=None):
        self.name, self.app, self.size, self.scale = name, app, size, scale
        # With nothing to wait for at its end: a program that never comes to rest would go on for ten more seconds.
        self.options = ["--size", f"{size[0]}x{size[1]}", "--scale", str(scale), f"--{theme}", "--wait", "0"]
        if scene:
            self.options += ["--scene", scene]
        self.files = list(files)
        self.lines = []  # Steps, with None where a frame is saved.
        self.track = []  # Where the pointer is in each frame.
        self.x, self.y = start or (size[0] * 0.62, size[1] * 0.72)
        self.down = False
        self.lines.append(f"move {self.x:.2f} {self.y:.2f}")

    # Time

    def frame(self, count=1):
        for _ in range(count):
            self.lines += [None, f"wait {1 / RATE:.7f}"]
            self.track.append((self.x, self.y, self.down))
        return self

    def step(self, *steps):
        """Steps that take no time."""
        self.lines += steps
        return self

    def settle(self):
        """Only for the start of a take, before its first frame."""
        return self.step("settle")

    # The pointer

    def place(self, x, y):
        """Puts the pointer there at once."""
        self.x, self.y = x, y
        return self.step(f"move {x:.2f} {y:.2f}")

    def glide(self, x, y, seconds=0.5, bend=0.06):
        """Moves the pointer there along a slight curve."""
        x0, y0 = self.x, self.y
        count = max(1, round(seconds * RATE))
        dx, dy = x - x0, y - y0
        for i in range(1, count + 1):
            e = smooth(i / count)
            side = math.sin(math.pi * e) * bend
            self.x, self.y = x0 + dx * e - dy * side, y0 + dy * e + dx * side
            self.lines.append(f"move {self.x:.2f} {self.y:.2f}")
            self.frame()
        return self

    def to(self, key, seconds=0.5, at=(0.5, 0.5), bend=0.06):
        """Glides to a part of an element, which is looked up as it is now."""
        x, y, w, h = self.where(key)
        return self.glide(x + w * at[0], y + h * at[1], seconds, bend)

    def press(self):
        self.down = True
        return self.step("down")

    def release(self):
        self.down = False
        return self.step("up")

    def scroll(self, dy, seconds):
        """Turns the wheel evenly, with a gentle start and end."""
        count, done = max(1, round(seconds * RATE)), 0.0
        for i in range(1, count + 1):
            now = dy * smooth(i / count)
            self.lines.append(f"scroll 0 {now - done:.3f}")
            done = now
            self.frame()
        return self

    # Running it

    def command(self):
        return [str(program(self.app)), *self.options, *map(str, self.files)]

    def run(self, lines):
        done = subprocess.run(self.command() + ["--script", "-"], input="\n".join(lines) + "\n", capture_output=True, text=True, cwd=HOME)
        if done.returncode:
            sys.exit(f"{self.name}: {done.stdout[-600:]}{done.stderr[-600:]}")
        return done.stdout

    def tree(self):
        return self.run([line for line in self.lines if line] + ["tree"])

    def where(self, key):
        """The box of the element with this key, or that shows this text."""
        for line in self.tree().splitlines():
            if f'#{key} ' in line + " " or f'"{key}"' in line:
                found = re.search(r"(-?[\d.]+),(-?[\d.]+) (-?[\d.]+)x(-?[\d.]+)", line)
                if found:
                    return tuple(map(float, found.groups()))
        sys.exit(f"{self.name}: there is no {key}")

    def save(self, jobs=24, only=None, crop=None, into=None):
        """Saves its frames, or those from `only[0]` up to `only[1]`, cut to `crop`, a box in points."""
        folder = CLIPS / (into or self.name)
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        total = len(self.track)
        first, end = only or (0, total)
        count = end - first
        jobs = min(jobs, max(1, count // 3))

        def part(job):
            wanted = [n for n in range(first, end) if (n - first) * jobs // count == job]
            lines, number = [], 0
            for line in self.lines:
                if line is None:
                    if number in wanted:
                        lines.append(f"snap {folder}/{number:05d}.png")
                        if number == wanted[-1]:
                            break
                    number += 1
                else:
                    lines.append(line)
            self.run(lines)
            if crop:
                from PIL import Image
                Image.MAX_IMAGE_PIXELS = None
                box = tuple(round(v * self.scale) for v in (crop[0], crop[1], crop[0] + crop[2], crop[1] + crop[3]))
                for n in wanted:
                    path = folder / f"{n:05d}.png"
                    Image.open(path).convert("RGB").crop(box).save(path, compress_level=1)

        with ThreadPoolExecutor(jobs) as pool:
            list(pool.map(part, range(jobs)))
        (folder / "pointer.txt").write_text("".join(f"{x:.3f} {y:.3f} {int(d)}\n" for x, y, d in self.track))
        x, y, w, h = crop or (0, 0, *self.size)
        (folder / "take.txt").write_text(f"{self.app} {first} {end} {x} {y} {w} {h} {self.scale}\n")
        print(f"{folder.name}: frames {first} to {end}", flush=True)
        return self
