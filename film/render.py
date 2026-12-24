#!/usr/bin/env python3
"""render.py [--draft] [--from S] --to S [--audio FILE] [--out FILE]: draws the film in parallel, as many lossless pieces.

encode.py makes the finished files from them. With --out it also makes one here, for a look at it.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from record import program

HOME = Path(__file__).resolve().parent.parent
WORK = HOME / "build/film"
FFMPEG = next((WORK / "py").glob("lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg-*"))
RATE = 60

a = argparse.ArgumentParser()
a.add_argument("--draft", action="store_true")
a.add_argument("--from", dest="start", type=float, default=0)
a.add_argument("--to", type=float, required=True)
a.add_argument("--audio")
a.add_argument("--out")
a.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 4) * 7 // 8), help="how many pieces at a time; each takes up to 0.8 GB of memory")
a.add_argument("--program", default=str(program("film")))
a.add_argument("--clips", default="build/film/clips")
a.add_argument("--parts", help="the folder for the pieces")
a = a.parse_args()

scale, over, blur = (1, 1, 2) if a.draft else (2, 2, 4)
size = f"{1920 * scale}x{1080 * scale}"
first, last = round(a.start * RATE), round(a.to * RATE)
parts = Path(a.parts).resolve() if a.parts else WORK / ("parts-draft" if a.draft else "parts")
shutil.rmtree(parts, ignore_errors=True)
parts.mkdir(parents=True)
STEP = min(30, max(4, (last - first) // (a.jobs * 3)))
begun = time.time()


def part(at):
    end = min(at + STEP, last)
    draw = subprocess.Popen([a.program, "--clips", a.clips, "--from", str(at), "--to", str(end), "--scale", str(scale), "--over", str(over), "--blur", str(blur)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=HOME)
    out = parts / f"{at:06d}.mkv"
    keep = ["-qp", "0", "-preset", "ultrafast"] if not a.draft else ["-crf", "12", "-preset", "ultrafast"]
    done = subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", str(RATE), "-i", "-", "-threads", "2",
                           "-c:v", "libx264rgb", *keep, out], stdin=draw.stdout, capture_output=True, text=True)
    complaints = draw.stderr.read().decode()
    if draw.wait() or done.returncode or complaints:
        print(f"{at}: {complaints[-400:]} {done.stderr[-400:]}", file=sys.stderr, flush=True)
        return None
    return out


with ThreadPoolExecutor(a.jobs) as pool:
    files = list(pool.map(part, range(first, last, STEP)))
if None in files:
    sys.exit("some pieces are missing")
print(f"drawn in {time.time() - begun:.0f} s", flush=True)
(parts / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
if not a.out:
    sys.exit()
command = [FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", parts / "list.txt"]
if a.audio:
    command += ["-ss", str(a.start), "-t", str(a.to - a.start), "-i", a.audio]
crf, preset = ("20", "veryfast") if a.draft else ("15", "slow")
command += ["-map_metadata", "-1", "-r", str(RATE), "-vf", f"setpts=N/{RATE}/TB,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,"
            "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
            "-c:v", "libx264", "-crf", crf, "-preset", preset, "-profile:v", "high", "-bf", "2", "-g", "120", "-aq-mode", "3",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]
if a.audio:
    command += ["-c:a", "aac", "-b:a", "320k", "-shortest"]
subprocess.run([*command, a.out], check=True)
print(f"{a.out}: {os.path.getsize(a.out) / 1e6:.1f} MB, {time.time() - begun:.0f} s in all")
