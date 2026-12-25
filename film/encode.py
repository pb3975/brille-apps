#!/usr/bin/env python3
"""encode.py [NAME...]: makes the files that are shown, from the lossless pieces of render.py and the finished sound.

    build/film/py/bin/python film/encode.py [youtube] [x] [web] [web-av1] [readme] [--audio FILE] [--parts FOLDER] [--out FOLDER]

Each is made from the pieces and none from another, since every encoder adds its own faults.
"""
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
WORK = HOME / "build/film"
FFMPEG = next((WORK / "py").glob("lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg-*"))
# What a player needs to know to show the right colors.
TAGS = "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
EXACT = "out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
SMALL = f"scale=1920:1080:{EXACT}"

FILES = {
    # 4K for an upload: 10 bits, so that the dark glows have no steps after the site has encoded it once more.
    "youtube": ("brille-4k.mp4", f"scale={EXACT},format=yuv420p10le,{TAGS}",
                ["-c:v", "libx265", "-crf", "12", "-preset", "medium", "-tag:v", "hvc1", "-x265-params",
                 "log-level=error:keyint=60:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited:aq-mode=3"], "384k"),
    # 1080p that every program and browser plays, below the limits that X sets.
    "x": ("brille-1080p.mp4", f"{SMALL},format=yuv420p,{TAGS}",
          ["-c:v", "libx264", "-crf", "16", "-preset", "slow", "-profile:v", "high", "-maxrate", "20M", "-bufsize", "30M", "-g", "120", "-bf", "2", "-aq-mode", "3"], "256k"),
    # For a web page: the second one for the browsers that can, and the first for all others.
    "web": ("brille-web.mp4", f"{SMALL},format=yuv420p,{TAGS}",
            ["-c:v", "libx264", "-crf", "20", "-preset", "slow", "-profile:v", "high", "-maxrate", "8M", "-bufsize", "16M", "-g", "240", "-aq-mode", "3"], "160k"),
    "web-av1": ("brille-web-av1.mp4", f"{SMALL},format=yuv420p10le,{TAGS}",
                ["-c:v", "libsvtav1", "-crf", "27", "-preset", "5", "-g", "240", "-svtav1-params", "tune=0"], "160k"),
    # For a README on GitHub: every second frame, in 720p. A file that is dropped into a page there has at most 10 MB.
    "readme": ("brille-readme.mp4", f"framestep=2,scale=1280:720:{EXACT},format=yuv420p,{TAGS}",
               ["-r", "30", "-c:v", "libx264", "-crf", "24", "-preset", "veryslow", "-profile:v", "high", "-maxrate", "2M", "-bufsize", "4M", "-g", "240", "-aq-mode", "3"], "128k"),
}

a = argparse.ArgumentParser()
a.add_argument("names", nargs="*")
a.add_argument("--audio", default=str(WORK / "score/score.wav"))
a.add_argument("--parts", default=str(WORK / "parts"))
a.add_argument("--out", default=str(WORK / "out"))
a = a.parse_args()
Path(a.out).mkdir(parents=True, exist_ok=True)


def one(name):
    begun = time.time()
    file, change, how, sound = FILES[name]
    path = Path(a.out) / file
    done = subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", Path(a.parts) / "list.txt", "-i", a.audio,
                           "-map", "0:v", "-map", "1:a", "-map_metadata", "-1", "-vf", f"setpts=N/60/TB,{change}", "-r", "60", *how,
                           "-c:a", "aac", "-aac_pns", "0", "-b:a", sound, "-shortest", "-movflags", "+faststart", path], capture_output=True, text=True, env={**os.environ, "SVT_LOG": "1"})
    if done.returncode:
        print(f"{path}: {done.stderr[-600:]}", file=sys.stderr, flush=True)
        return True
    print(f"{path}: {os.path.getsize(path) / 1e6:.1f} MB, {time.time() - begun:.0f} s {done.stderr[-600:]}", flush=True)
    return False


with ThreadPoolExecutor(4) as pool:
    failed = any(list(pool.map(one, a.names or FILES)))
raise SystemExit(failed)
