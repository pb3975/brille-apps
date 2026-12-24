#!/usr/bin/env python3
"""Makes the film's fonts, with the kerning that Brille reads, and the outlines of the letters that the camera flies through.

    build/film/py/bin/python film/fonts.py        writes build/film/fonts/*.ttf and build/film/fonts/letters.txt
"""
import sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HOME = Path(__file__).resolve().parent.parent
OUT = HOME / "build/film/fonts"
PLAIN = OUT / "plain"

source = (HOME / "brille/fonts/build.py").read_text().rsplit("\nmain()", 1)[0]
builder = {"__name__": "builder"}
exec(compile(source, "brille/fonts/build.py", "exec"), builder)


def fonts():
    for name in ("InterDisplay-SemiBold.ttf", "InterDisplay-Medium.ttf", "JetBrainsMono-Medium.ttf"):
        (OUT / name).write_bytes(builder["build"](PLAIN / name, False))


def flat(commands, steps=96):
    """The contours of a glyph as points."""
    contours, now = [], []
    for name, points in commands:
        if name == "moveTo":
            now = [points[0]]
        elif name == "lineTo":
            now.append(points[0])
        elif name == "qCurveTo":
            # Between two points off the curve there is one on it.
            on = now[-1]
            for i, off in enumerate(points[:-1]):
                last = i == len(points) - 2
                end = points[-1] if last else ((off[0] + points[i + 1][0]) / 2, (off[1] + points[i + 1][1]) / 2)
                for k in range(1, steps + 1):
                    t = k / steps
                    a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
                    now.append((a * on[0] + b * off[0] + c * end[0], a * on[1] + b * off[1] + c * end[1]))
                on = end
        elif name in ("closePath", "endPath"):
            contours.append(now)
        else:
            sys.exit(f"a curve of another kind: {name}")
    return contours


def area(points):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) / 2


def letters():
    """For each letter a line with the font and the letter's number, and one for each contour, the outer ones first, in parts of an em, with y down."""
    lines = []
    for name, file, wanted in (("semibold", "Inter-SemiBold.ttf", "0"), ("medium", "Inter-Medium.ttf", "Notfund")):
        font = TTFont(PLAIN / file)
        glyphs, cmap, em = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
        for letter in wanted:
            glyph = cmap[ord(letter)]
            pen = DecomposingRecordingPen(glyphs)
            glyphs[glyph].draw(TransformPen(pen, (1 / em, 0, 0, -1 / em, 0, 0)))
            contours = sorted(flat(pen.value), key=lambda c: -abs(area(c)))
            lines.append(f"glyph {name} {ord(letter)}")
            for contour in contours:
                lines.append("contour " + " ".join(f"{x:.6f},{y:.6f}" for x, y in contour))
    (OUT / "letters.txt").write_text("\n".join(lines) + "\n")
    print(f"{len(lines)} lines of letters")


if __name__ == "__main__":
    fonts()
    letters()
