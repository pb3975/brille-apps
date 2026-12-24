#!/usr/bin/env python3
"""score.py [--parts]: composes, mixes and masters the music and the sounds of the film.

Going in builds a chord, coming back plays it as a melody. A low D never stops. Each world that the camera falls into adds
a note to it, at the bottom all of them fall into that D, and on the way up they return from top to bottom.

Writes build/film/score/score.wav (the master), and music.wav and effects.wav, whose sum is the mix before the master.
With --parts it also keeps each instrument by itself in build/film/score/parts.
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile

sys.dont_write_bytecode = True
from sound import (BEFORE, SR, Bus, band, bass, breath, db, drone, duck, echo, edges, felt, finish, forget, glass, gleam, glue, kick, loudness, luck,
                   note, overtones, pulse, rattle, room, shake, swell, tap, tick, tone, true_peak, voice, wet, wind)

OUT = Path(__file__).resolve().parent.parent / "build/film/score"
LENGTH = 76.8
BEAT = 0.6                                                 # 100 beats a minute, a bar is 2.4 s

# THE CUE SHEET. Seconds of the film. If the picture moves, move its line here: the music follows.
# Second, what happens, its end or its note, and how strong or on which side.
CUES = [
    # 1. The eye
    (0.60, "rattle", 1.12, 0.80),
    (1.80, "light", 3.60, 1.00),
    (5.70, "dive", 7.20),
    # 2. The name
    (7.20, "arrive", "D3"),
    (9.00, "click", "D4"),
    (10.20, "click", "F#4"),
    (11.40, "click", "A4"),
    (12.30, "dive", 13.20),
    # 3. An app
    (13.20, "arrive", "A3"),
    (13.20, "quarters", 21.60),
    (14.40, "say", "D3"),
    (15.60, "say", "F#3"),
    (16.80, "say", "A3"),
    (18.00, "click", "D4"),
    (18.60, "click", "E4"),
    (19.20, "click", "F#4"),
    (20.40, "click", "D4"),
    (20.70, "dive", 21.60),
    # 4. A spreadsheet
    (21.60, "arrive", "E4"),
    (21.60, "drum", 29.40, 0.85),
    (21.60, "eighths", 31.20, 0.80),
    (22.20, "minor", "F4"),
    (23.40, "click", "F4"),
    (24.00, "key", "A4", 0.75),
    (24.30, "key", "D4", 0.62),
    (24.60, "key", "D4", 0.70),
    (25.20, "enter", "F#4"),
    (26.70, "dive", 27.60),
    # 5. A word processor
    (27.60, "arrive", "F#4"),
    (29.40, "key", "C#5", 0.50),
    (30.00, "key", "B4", 0.60),
    (30.30, "key", "A4", 0.64),
    (30.60, "key", "G4", 0.68),
    (30.90, "key", "F#4", 0.74),
    (31.20, "key", "E4", 0.90),
    (31.20, "not found", 32.40),
    (31.50, "key", "D4", 0.34),
    (32.40, "statement", 37.50),
    (37.50, "dive", 38.40),
    # 6. A molecule viewer
    (38.40, "arrive", "B4"),
    (39.00, "turning", 45.00),
    (40.80, "flight", 45.00),
    (44.50, "pass", 0.90, 0.75),                           # when an atom is largest, from the recording of Helix
    (44.57, "pass", -0.40, 0.85),
    (44.67, "pass", 0.60, 0.90),
    (44.82, "pass", 0.95, 0.95),
    (44.92, "pass", 0.80, 1.00),
    (45.00, "dive", 45.60),
    # 7. A pinball table
    (45.60, "arrive", "C#5"),
    (45.60, "drum", 49.50, 1.00),
    (45.60, "sixteenths", 49.50),
    (46.20, "pull", 46.80),
    (46.80, "let go", 47.40),
    (47.57, "hit", "A5", 0.80),
    (47.70, "hit", "F#5", 0.65),
    (47.88, "hit", "B5", 0.78),
    (48.03, "hit", "C#6", 0.72),
    (48.40, "hit", "A5", 0.80),
    (48.67, "hit", "D6", 0.85),
    (48.75, "hit", "F#5", 0.74),
    (49.27, "hit", "F#6", 0.90),
    (49.50, "swallow", 50.40),
    (49.50, "dive", 50.40),
    # 8. The tool that drew the eye
    (50.40, "arrive", "F#5"),
    (50.40, "rattle", 50.92, 0.62),
    (51.60, "drum", 55.20, 0.55),
    (51.60, "eighths", 55.20, 0.50),
    (52.20, "bend", 53.40),
    (54.60, "click", "A4"),
    (54.60, "let back", None),
    (55.20, "fall", 57.60),
    # 9. The bottom
    (57.60, "arrive", "A5"),
    (57.60, "dot", None, 1.00),
    (58.20, "dot", None, 0.85),
    (58.80, "dot", None, 0.92),
    (59.40, "dot", None, 1.00),
    # 10. From the pixels up
    (62.40, "rise", 64.20),
    (62.40, "back", "A5", 0.33),
    (64.50, "back", "F#5", 0.50),
    (64.80, "back", "C#5", 0.52),
    (65.10, "back", "B4", 0.55),
    (65.70, "back", "F#4", 0.60),
    (66.00, "back", "E4", 0.70),
    (66.30, "back", "A3", 0.72),
    (66.60, "back", "D3", 0.76),
    (64.20, "crescendo", 67.20),
    (66.30, "dive", 67.20),
    # 11. Open
    (67.20, "home", 72.60),
    (70.20, "word", "D3", 0.66),
    (70.80, "word", "A3", 0.62),
    (71.40, "word", "D4", 0.78),
    (73.20, "light", 75.00, 0.45),
]

# THE MIX. Fader in dB; what goes to the small room, to the hall and to the echo, in dB; how much of the ducking it takes; its group.
OFF = -99
MIX = {
    "air":       (-20.0, -16, -6, OFF, 0.0, "world"),
    "drone":     (-15.5, OFF, OFF, OFF, 1.0, "floor"),
    "ring":      (-27.0, OFF, -12, OFF, 0.0, "floor"),
    "deep":      (-9.0, -10, -12, OFF, 0.0, "floor"),
    "pad":       (-15.5, -14, -7, OFF, 1.0, "world"),
    "pulse":     (-6.5, -9, -12, -13, 0.6, "world"),
    "bass":      (-1.0, OFF, OFF, OFF, 2.3, "world"),
    "kick":      (2.5, -22, OFF, OFF, 0.0, "world"),
    "shake":     (-3.5, -9, -20, OFF, 0.0, "world"),
    "turning":   (-5.0, -10, -4, -15, 0.0, "world"),
    "notes":     (-4.5, -10, -4, -20, 0.0, "notes"),
    "chords":    (-3.5, -10, -4, OFF, 0.0, "notes"),
    "swell":     (-1.5, -18, OFF, OFF, 0.0, "dives"),
    "crescendo": (-7.5, -14, OFF, OFF, 0.0, "notes"),
    "ticks":     (0.0, -14, -20, OFF, 0.0, "picture"),
    "taps":      (2.5, -8, -15, OFF, 0.0, "picture"),
    "hits":      (-7.0, -9, -7, -13, 0.0, "picture"),
    "rattle":    (-8.5, -18, OFF, OFF, 0.0, "picture"),
    "light":     (-20.5, -12, 0, OFF, 0.0, "picture"),
    "breath":    (-1.0, -14, -10, OFF, 0.0, "picture"),
}
EFFECTS = "picture"
HEAD = -7.0                                                # room above the mix, so that the stems never clip
# The tone of the master, as (Hz, dB), and what is left of the difference between left and right.
MASTER_TONE = [(18, -40), (25, -12), (31, -2), (38, 0), (110, 0), (147, -2), (200, -0.2), (300, -1.2), (700, -0.5), (1500, 2.4), (3000, 4.6), (4500, 3.4), (6500, 1.4),
               (9500, 4.0), (14000, 6.0), (20000, -4)]
MASTER_SIDE = [(70, -40), (110, -10), (180, -1), (260, 0)]


def cues(what):
    return [c for c in CUES if c[1] == what]


def up(name, by=1):
    """The same note some octaves higher or lower."""
    return name[:-1] + str(int(name[-1]) + by)


def when(what, i=0):
    return cues(what)[i][0]


def until(what, i=0):
    return cues(what)[i][2]


def between(start, end, step):
    """Every step from the start on, without the end."""
    return [start + i * step for i in range(int(np.ceil((end - start) / step - 1e-6)))]


RATE = 200                                                 # tracks have this many steps a second
clock = np.arange(round(LENGTH * RATE) + 1) / RATE


def line(*points):
    """A track through these points (second, value)."""
    assert all(a[0] <= b[0] for a, b in zip(points, points[1:])), f"these points are not in order, since a cue has moved past another: {points}"
    return np.interp(clock, *zip(*points))


def smooth(u, start=0.85):
    """How the film's pointer and wheel move (film/record.py)."""
    u = np.clip(u, 0, 1) ** start
    return u * u * u * (u * (u * 6 - 15) + 10)


def fine(track):
    return np.interp(np.arange(round(LENGTH * SR)) / SR, clock, track)[:, None]


events = []                                                # what is played: (instrument in the mix, second, sound, gain, side)


def play(part, second, sound, gain=1.0, where=0.0):
    """Notes down a sound: a track, or an instrument with what it is asked to play."""
    events.append((part, second, sound, gain, where))


def silences(group):
    """When the two silences of the film end for these instruments. What rang before must not come back after it: no tail, no echo, no room."""
    after = [when("statement") - 0.06, until("swallow") - 0.012]
    return {"world": after, "notes": after, "picture": after[1:]}.get(group, [])


def perform():
    """Lets everybody play what is noted down, a few at the same time."""
    buses = {name: Bus(LENGTH) for name in MIX}
    with ThreadPoolExecutor(6) as pool:
        sounds = pool.map(lambda e: e[2] if isinstance(e[2], np.ndarray) else e[2][0](*e[2][1:]), events)
        for (part, second, _, gain, where), sound in zip(events, sounds):
            for end in silences(MIX[part][-1]):
                if second < end and part not in ("pad", "air"):   # these two go on
                    sound = edges(sound[: round((end - second) * SR)], 0, 0.02)
            buses[part].add(second, sound, gain, where)
    return {name: bus.x for name, bus in buses.items()}


# THE LOW D

def low():
    bottom, rise, home, silence, statement = until("fall"), when("rise"), when("home"), when("not found"), when("statement")
    level = line((0, -7), (3.0, -1.5), (when("arrive"), 0), (silence + 0.1, 0), (silence + 0.5, -5), (statement - 0.2, -5), (statement + 0.3, 0), (bottom - 0.6, 0),
                 (bottom + 0.2, -6), (rise, -6), (home - 0.3, -0.5), (home + 0.05, 3), (home + 2.4, 2), (home + 5, -1), (LENGTH - 2.4, -4), (LENGTH, -7))
    play("drone", 0, drone(LENGTH) * fine(db(level)))
    # On small speakers only its overtones are there. They lead where it is alone: at the start, at the bottom and at the end.
    alone = line((0, 10), (2.0, 8), (until("dive"), -3), (when("arrive", 1), -9), (bottom - 0.6, -9), (bottom + 0.6, 0), (rise, 1), (home - 0.5, -9), (home + 3, -9), (LENGTH - 3.5, 3), (LENGTH, 10))
    play("ring", 0, overtones(LENGTH) * fine(db(alone + level)))
    for i, strong in ((1, 0.50), (4, 0.50), (6, 0.56)):   # where no drum lands, a soft low string does
        play("deep", when("arrive", i), (felt, "D2", strong, 4.0, i), 1.1)
    # On "Not found" one deep note, and nothing else.
    note = felt("D2", 0.6, 3.0)
    play("deep", silence, band(note, None, 420, 2) * np.exp(-np.arange(len(note)) / SR / 0.6)[:, None], 2.4)
    play("deep", silence, (kick, 0.8, "D2", 1.4), 0.45)


def air():
    """Wind on glass, hardly there: around the eye, in the flight, and at the end."""
    start, fall, flight, home = when("light"), when("dive"), when("flight"), when("home")
    for begin, end, names, top in ((start, when("arrive"), ("D4", "A4", "D5", "A5"), fall + 1), (when("arrive", 4), when("dive", 5), ("A4", "B4", "E5", "F#5"), flight + 3.5), (home, LENGTH - 2.0, ("A4", "D5", "F#5", "A5"), home + 3)):
        n = round((end - begin) * SR)
        shape = np.interp(np.arange(n) / SR + begin, (begin, top, end), (0, 1, 0)) ** 1.5
        play("air", begin, wind(names, round(end - begin, 3), 160.0, 1)[:n] * shape[:, None])


# THE CHORD THAT IS BUILT

def sing(freq, level, light, seed, wide, steady=False):
    """A voice of the pad, from where it starts to where it ends."""
    on = np.flatnonzero(level > db(-60))
    a, b = max(0, on[0] - 1), min(len(clock), on[-1] + 2)
    level = np.where(level > db(-60), level, 0)
    play("pad", clock[a], (voice, freq[a:b], level[a:b], light[a:b], seed, 7, 6.5, wide, round(freq[a] * clock[a] % 1, 6) if steady else None))


def held():
    """The pad. Each arrival adds a voice. It bends with the slider, falls into the low D with the zoom, and comes back out of it."""
    arrivals = {c[2]: c[0] for c in cues("arrive")}
    silence, statement, talk = when("not found"), when("statement"), until("statement")
    narrow, table, gulp, tool = until("flight"), when("sixteenths"), when("swallow"), when("arrive", 6)
    bend, back, fall, bottom = cues("bend")[0], when("let back"), when("fall"), until("fall")
    whole = line((0, -9), (when("arrive", 1), -9), (when("click", 3), -8), (when("arrive", 2), -4), (when("enter") - 0.05, -4.5), (when("enter") + 0.1, -1.5), (when("arrive", 3), -2.5),
                 (silence - 1.2, -4), (silence, -6), (statement - 0.05, -6), (statement + 0.4, -3), (statement + 3, -5), (talk, -6),
                 (when("arrive", 4), -5.5), (when("flight"), -7), (narrow - 1.4, -4), (narrow - 0.6, -3), (narrow, -3), (table, -1), (table + 0.5, 0), (gulp, 0), (tool, -5), (tool + 1.0, -1),
                 (fall, -1), (fall + 1.4, -3), (bottom - 0.2, -14), (bottom + 0.1, -40), (bottom + 0.3, -70))
    light = line((0, 0.30), (when("arrive", 1), 0.36), (when("arrive", 2), 0.42), (when("enter") - 0.1, 0.28), (when("enter") + 0.3, 0.55), (silence - 1.2, 0.5), (silence, 0.15),
                 (statement, 0.50), (talk, 0.32), (when("flight"), 0.3), (narrow - 0.5, 0.85), (narrow, 0.45), (table, 0.60), (gulp, 0.75), (tool, 0.35), (bend[0], 0.45),
                 (bend[2], 0.70), (back, 0.66), (back + 0.1, 0.45), (fall, 0.55), (bottom, 0.0))
    bent = 2 * (smooth((clock - bend[0]) / (bend[2] - bend[0])) - np.clip((clock - back) / 0.045, 0, 1))
    down = smooth((clock - fall) / (bottom - fall), 1.0)
    for i, name in enumerate(["D3", "A3", "E4", "F#4", "B4", "C#5", "F#5"]):
        start, f = arrivals[name], note(name) if name != "A3" else 1.5 * note("D3")   # the fifth is pure, as in the low D
        begin = when("minor") if name == "F#4" else start
        grow = [(begin - 0.01, -80), (begin, -34), (begin + 0.25, -9), (begin + 1.1, 0), (begin + 5, -4)]
        if name == "F#4":
            enter = when("enter")
            grow = [(begin - 0.01, -80), (begin, -40), (begin + 0.4, -6), (begin + 1.2, 6), (enter - 0.02, 7), (enter + 0.12, 7), (enter + 1.6, 1), (start, -3), (start + 0.5, 1), (start + 5, -3)]
        level = whole + line(*grow)
        if name == "E4":                                   # leaves room for the F next to it, and for the plain chord
            level += line((when("minor"), 0), (when("minor") + 0.4, -15), (when("enter") + 0.8, -15), (when("enter") + 1.8, -5), (silence, 0), (silence + 0.3, -80), (talk + 0.5, -80), (talk + 1.5, 0))
        if name == "F#4":                                  # gives way to the G of the turning thirds
            level += line((when("arrive", 4), 0), (when("turning"), -14), (table - 0.1, -14), (table, 0))
        if name != "B4":
            level += line((narrow - 0.8, 0), (narrow - 0.05, -80), (table - 0.02, -80), (table + 0.12, 0))
        else:
            level += line((narrow - 0.8, 0), (narrow, 1), (table, 1), (table + 0.4, 0))
        if name == "C#5":                                  # a D sharp would rub against the low D
            level -= 12 * bent
        track = f * 2 ** (bent * (i > 0) / 12)              # the lowest stays with the low D, or the two would growl
        if name == "F#4":
            track *= 2 ** ((np.clip((clock - when("enter")) / 0.045, 0, 1) - 1) / 12)
        if name in ("A3", "F#4"):                          # the neighbour chord of the statement: B and G, and home again
            there, again = statement + 4 * BEAT, statement + 6 * BEAT
            track *= 2 ** ((np.clip((clock - there) / 0.07, 0, 1) - np.clip((clock - again) / 0.07, 0, 1)) * (2 if name == "A3" else 1) / 12)
        goal = note("D2" if name == "D3" else "D3" if i < 5 else "D4")
        track = track * (goal / track) ** down
        if name == "D3":                                   # melts into the low D before the two can beat
            level += line((fall + 1.0, 0), (fall + 1.5, -30), (bottom, -60))
        sing(track, db(level) * (360 / f) ** 0.35, np.clip(light + 0.05 * (i > 3), 0, 1), i, 0.35 if i == 0 else 0.6 if i == 1 else 0.9, i < 2)

    # On the way back the voices leave the low D again. Back at the eye they are the whole chord.
    rise, spread, home, gone = when("rise"), until("rise"), when("home"), until("home")
    whole = line((rise - 0.01, -80), (rise, -40), (rise + 0.3, -22), (rise + 0.9, -13), (spread, -6), (home - 0.9, -5.5), (home - 0.05, -4.5), (home, 1), (home + 1.6, -4), (home + 3.0, -10), (gone, -20), (gone + 2.4, -42), (gone + 3.4, -70))
    light = line((rise, 0), (spread, 0.25), (home - 0.3, 0.75), (home, 0.95), (home + 2, 0.6), (gone, 0.1))
    out = smooth(((clock - rise) / (spread - rise)).clip(0), 1.0)
    for i, (name, own) in enumerate([("D3", -3), ("A3", 0), ("D4", -2), ("F#4", 0), ("A4", -4), ("E5", -11), ("B4", -6), ("C#5", -6), ("F#5", -1), ("A5", -3)]):
        f, first = note(name), note("D3" if i < 3 else "D4")
        stay = line((home + 1.6, -80), (home + 2.0, -5), (gone, -4), (gone + 2.4, -9), (gone + 4.0, -60)) if name == "F#4" else -80   # it ends in major
        sing(first * (f / first) ** out, db(np.maximum(whole, stay) + own) * (360 / f) ** 0.35, light, 20 + i, 0.35 if i == 0 else 0.9, i == 0)


def arrivals():
    """A soft pluck with a long tail for each world, and the same notes again on the way out."""
    under = {"D3": "D2", "A3": "D3", "E4": "A3", "F#4": "D3", "B4": "F#4", "C#5": "F#4", "F#5": "A4", "A5": "D5"}
    for i, (second, _, name) in enumerate(cues("arrive")):
        strong = [0.75, 0.70, 0.72, 0.72, 0.62, 0.72, 0.60, 0.40][i]
        long = (1.5, 0, 0.6) if name == "E4" else (8.0,)    # the E makes room for the F
        play("notes", second, (felt, name, strong, *long), 1.45 if i < 7 else 0.95)
        play("notes", second + 0.004, (felt, under[name], strong * 0.7, 7.0), 0.55)
        high = up(name, 2 if name in ("D3", "A3") else 1)
        play("notes", second, (glass, high, 0.5, 5.0, 0.012), 0.16 if i < 5 else 0.12 if i == 5 else 0.07)
    back = cues("back")
    for i, (second, _, name, strong) in enumerate(back):
        # The pedal comes up when the whole chord is struck, and between two neighbours, which would rub.
        close = i + 1 < len(back) and note(name) / note(back[i + 1][2]) < 1.15
        long = (back[i + 1][0] if close else when("home")) - second + 0.25
        play("notes", second, (felt, name, strong, long, 0, 0.3), 1.1)
        play("notes", second, (glass, up(name), 0.5, 3.5, 0.010), 0.16 * strong)
        if i > 5:                                          # below the last two the bass comes home, from the fifth
            play("notes", second, (felt, "A2" if name == "A3" else "D2", strong * 0.85, long, 0, 0.3), 0.6)
    for i, (second, _, name) in enumerate(cues("say")):
        play("notes", second, (felt, name, 0.62, 2.0 if i < 2 else 4.0, 0, 0.6), 0.95, -0.12)
        play("notes", second, (glass, up(name), 0.4, 3.0, 0.012), 0.12, -0.12)
    for second, _, name, strong in cues("word"):
        play("notes", second, (felt, name, strong, 6.0), 1.1)
        play("notes", second, (glass, "A4" if name == "A3" else "D5", 0.45, 4.0, 0.006), {"D3": 0.42, "A3": 0.08, "D4": 0.22}.get(name, 0.2))


def chords():
    # Red turns black: from minor to major, in one frame.
    enter = when("enter")
    for name, strong in (("D3", 0.62), ("A3", 0.5), ("D4", 0.45), ("F#4", 0.72), ("A4", 0.40)):
        play("chords", enter, (felt, name, strong, 5.0), 0.8)
    play("chords", enter, (glass, "F#5", 0.5, 4.0, 0.008), 0.16)
    # The statement: a plain chord, its neighbour, and home again.
    start = when("statement")
    for at, long, gain, names in ((0, 4, 0.78, ("D2", "D3", "A3", "D4", "F#4")), (4, 2, 0.62, ("D3", "B3", "G4")), (6, 10, 0.58, ("D3", "A3", "D4", "F#4"))):
        for i, name in enumerate(names):
            top = i == len(names) - 1
            play("chords", start + at * BEAT + 0.001 * i, (felt, name, 0.78 if top else 0.52, long * BEAT + 0.25, at, 0.28), gain, (i - 2) * 0.08)
    # Home. The bass is there at last.
    home = when("home")
    for i, (name, strong) in enumerate((("D1", 0.45), ("D2", 0.8), ("A2", 0.55), ("D3", 0.45), ("A3", 0.62), ("D4", 0.5), ("F#4", 0.70), ("B4", 0.34), ("C#5", 0.36), ("F#5", 0.55), ("A5", 0.50))):
        play("chords", home + 0.0004 * i, (felt, name, strong, 9.0), 0.85, 0 if i < 3 else (i - 6.5) * 0.07)
    for i, name in enumerate(("A5", "D6", "F#6")):
        play("chords", home + 0.002 * i, (glass, name, 0.5, 6.0, 0.010), 0.14, (i - 1) * 0.4)


def turning():
    """Broken thirds climb while the ball turns and grows, until only the B is left."""
    start, end = when("turning"), until("turning")
    hand = luck("turning")
    names = ["D4", "F#4", "E4", "G4", "F#4", "A4", "G4", "B4", "A4", "B4"]
    for i, second in enumerate(between(start, end, BEAT)):
        angle = i * 0.9
        second += hand.uniform(-0.004, 0.006)
        rings = 2 - i % 2 if i < 9 else 4                  # the pedal changes with each pair
        play("turning", second, (felt, names[i], 0.46 + 0.012 * i, rings * BEAT + 0.25, i, 0.28), 0.9 if i < 9 else 0.6, 0.55 * np.sin(angle) * (i < 9))
        play("turning", second, (glass, names[i][:-1] + "5", 0.4, 3.0, 0.02), 0.10 + 0.012 * i, 0.55 * np.sin(angle + 0.4) * (i < 9))
    for i, second in enumerate((end - 1.5 * BEAT, end - 0.5 * BEAT, end)):
        play("turning", second, (felt, "B4", 0.36, 3.0, 20 + i), 0.42)


# THE RATTLE, THE DRUM AND WHAT MOVES

def rhythm():
    hand = luck("hand")
    beats, table = [], when("sixteenths")
    for start, _, end, strong in cues("drum"):
        for i, second in enumerate(between(start, end, 2 * BEAT)):
            beats.append((second, strong * (1.0 if i % 2 == 0 else 0.9)))
    beats += [(table + 3.5 * BEAT, 0.5), (table + 5.5 * BEAT, 0.5)]
    for second, strong in beats:
        play("kick", second, (kick, 1.0), strong)
    play("kick", when("arrive"), (kick, 1.0), 0.48)        # once at the first landing, and once at home
    play("kick", when("home"), (kick, 1.0, "D2", 0.9), 0.75)

    pressed = [c[0] for c in CUES if c[1] in ("click", "key")]

    def shakes(start, end, step, pattern, gain):
        for i, second in enumerate(between(start, end, step)):
            u = (second - start) / (end - start)
            hard = pattern[i % len(pattern)] * hand.uniform(0.92, 1.08) * (0.5 if any(abs(second - press) < 0.01 for press in pressed) else 1)
            play("shake", second - BEFORE, (shake, round(hard, 3), i), gain(u), 0.10 * (-1) ** i)

    start, _, end = cues("quarters")[0]
    shakes(start, end, BEAT, [0.50, 0.62], lambda u: 0.55 + 0.25 * u)
    for start, _, end, strong in cues("eighths"):
        fade = until("drum") if start < when("statement") else LENGTH
        shakes(start, end, BEAT / 2, [0.55, 0.40, 0.80, 0.45], lambda u: strong * (1 if start + u * (end - start) < fade else 0.7))
    start, _, end = cues("sixteenths")[0]
    shakes(start, end, BEAT / 4, [0.62, 0.30, 0.46, 0.34, 0.95, 0.30, 0.50, 0.38], lambda u: 1.18)
    # It grows all the way back to the eye, and stops dead there.
    start, _, end = cues("crescendo")[0]
    play("crescendo", start, (rattle, end - start, tuple((0.05 + 0.95 * u ** 1.9) * (1 - 0.12 * np.cos(2 * np.pi * u * 5)) for u in np.linspace(0, 1, 60)), 26, 31, 5))

    # A muted figure from the notes that the chord has so far.
    def figure(start, end, step, names, strong, open, first=0):
        for i, second in enumerate(between(start, end, step)):
            u, name = (second - start) / (end - start), names[(i + first) % len(names)]
            if name:
                accent = 1.0 if (i + first) % 4 == 0 else 0.72 if i % 2 == 0 else 0.62
                play("pulse", second + hand.uniform(-0.003, 0.004), (pulse, name, round(accent * hand.uniform(0.9, 1.08), 2), open(u), 0.17), strong(u), 0.45 * np.sin(i * 1.3))

    sheet, enter, text, last = when("drum"), when("enter"), when("arrive", 3), until("drum")
    first = when("click", 3)
    figure(first, sheet, BEAT / 2, ["D3", "A3"], lambda u: 0.30 + 0.35 * u, lambda u: 700 + 300 * u)
    figure(sheet, enter, BEAT / 2, ["D3", "A3", "F4", "A3", "D3", "A3", "F4", "D4"], lambda u: 0.80, lambda u: 1100)
    figure(enter + BEAT / 2, text, BEAT / 2, ["F#4", "A3", "D3", "A3", "E4", "A3", "F#4", "D4"], lambda u: 0.90, lambda u: 1500, 1)
    figure(text, last, BEAT / 2, ["D3", "A3", "F#4", "A3", "E4", "D4"], lambda u: 0.85, lambda u: 1400)
    figure(last, when("key", 4), BEAT / 2, ["D3", "A3"], lambda u: 0.5 - 0.2 * u, lambda u: 900)
    figure(table, when("swallow"), BEAT / 4, ["D3", "A3", "E4", "F#4", "B4", "F#4", "C#5", "A3", "D3", "B4", "E4", "F#4", "C#5", "A3", "B4", "F#4"], lambda u: 0.75 + 0.25 * u, lambda u: 1500 + 1500 * u)
    start = when("drum", 2)
    figure(start, when("bend"), BEAT / 2, ["D4", "A3"], lambda u: 0.5, lambda u: 1200)
    figure(when("let back"), when("fall"), BEAT / 2, ["A3", "D4"], lambda u: 0.6, lambda u: 1300)

    # The low D beats with the drum.
    for start, _, end, strong in cues("drum"):
        fast = start == table
        for i, second in enumerate(between(start, end, BEAT / 2)):
            hit = [0.9, 0.55, 0.35, 0.6][i % 4] if fast else [0.85, 0, 0, 0.42][i % 4]
            name = "A2" if fast and i % 8 == 5 else "D3" if fast and i % 8 == 7 else "D2"
            if hit:
                play("bass", second, (bass, name, hit, 0.34 if fast else 0.62), strong)
    return beats + [(when("arrive"), 0.6), (when("home"), 0.4)]


def dives():
    """The low breath before each beat, with the note that is already waiting on the other side."""
    names = {c[0]: c[2] for c in cues("arrive")}
    for i, (start, _, end) in enumerate(cues("dive")):
        play("swell", start, (swell, round(end - start, 4), names.get(end, "D3"), i), [0.70, 0.65, 0.70, 0.80, 0.75, 0.75, 0.80, 0.95][i])


# WHAT HAPPENS IN THE PICTURE

def picture():
    for i, (second, _, name) in enumerate(cues("click")):
        busy = any(c[0] <= second < c[2] for c in cues("eighths"))
        play("ticks", second, (tick, 0.95 if busy else 0.80, i))
        after = min([c[0] - second for c in cues("click") if c[0] > second], default=9)
        play("notes", second, (felt, name, round(0.48 + 0.03 * np.sin(2.1 * i), 3), *((after + 0.15, 1, 0.2) if after < 1 else (4.0, 1))), 0.72, 0.18)   # three in a row are a scale
        play("notes", second, (glass, up(name), 0.6, 3.0, 0.004), 0.17, 0.22)
    for i, (second, _, name, strong) in enumerate(cues("key")):
        play("taps", second, (tap, name, strong, i), 1.0, 0.06 * (-1) ** i)
    play("taps", when("enter"), (tap, "D4", 0.9, 9))
    for i, (second, _, _, strong) in enumerate(cues("dot")):
        play("ticks", second, (tick, 0.45 * strong, 20 + i))
    for i, (second, _, end, strong) in enumerate(cues("rattle")):
        play("rattle", second, (rattle, round(end - second, 4), (0.55, 0.9, 1.0, 0.95, 0.8, 0.55, 0.25, 0.06), 28.0, 29.5, i), strong, 0.22)
    for second, _, end, strong in cues("light"):
        r = luck("light")
        high = ["A5", "D6", "A6", "E6", "D6", "A6", "D7", "A5", "E6", "D6", "A6", "D7", "D6", "A5"]
        for i, name in enumerate(high):
            u = (i + r.uniform(0.0, 0.6)) / len(high)
            play("light", second + u * (end - second), (gleam, name, 0.6, 3.5, i), strong * (0.35 + 0.65 * np.sin(np.pi * min(1, u + 0.12))) * r.uniform(0.6, 1) * (0.45 if name in ("E6", "D7") else 1), -0.7 + 1.3 * u)
    for i, (second, _, side, strong) in enumerate(cues("pass")):
        play("breath", second - 0.24, (breath, strong, i), 1.0, side)
    # The spring of the plunger winds up one tooth after the other, and lets go: up the lane, to the first bumper.
    start, _, end = cues("pull")[0]
    for i, name in enumerate(["D3", "E3", "F#3", "A3", "B3", "D4", "E4", "F#4"]):
        play("taps", start + (end - start) * i / 8, (tap, name, 0.22 + 0.04 * i, 40 + i), 0.8, 0.3)
    start, _, end = cues("let go")[0]
    play("taps", start, (tap, "D3", 0.8, 50), 1.0, 0.3)
    for i, name in enumerate(["D4", "F#4", "B4", "D5", "E5"]):
        play("hits", start + (end - start) * i / 5, (glass, name, 0.35 + 0.05 * i, 1.6, 0.003, i), 0.32, 0.4 - 0.1 * i)
        play("hits", start + (end - start) * i / 5, (pulse, name, 0.6, 2200.0, 0.12, i), 0.35, 0.4 - 0.1 * i)
    for i, (second, _, name, strong) in enumerate(cues("hit")):
        side = [-0.35, 0.25, -0.10, 0.45, -0.45, 0.05, 0.40, -0.25][i]
        play("hits", second, (glass, name, strong, 2.2, 0.0025, i), 0.62, side)
        play("hits", second, (pulse, up(name, -1), strong, 2600.0, 0.16, i), 0.8, side)
        play("hits", second, (tap, name[:-1] + "5", 0.6 * strong, 60 + i), 0.45, side)


# THE MIX

def mix(beats, played):
    silence, statement = when("not found"), when("statement")
    gulp, tool, bottom = when("swallow"), until("swallow"), until("fall")
    dips = duck(LENGTH, beats, 1.0)
    small, hall = room((0.7, 0.95, 1.0, 0.95, 0.8, 0.55, 0.35), 0.008, 0.004, 9, 1), room((1.6, 3.0, 3.4, 3.2, 2.7, 2.0, 1.3), 0.032, 0.05, 0, 2)
    still = db(line((silence - 0.02, 0), (silence, -3), (silence + 0.07, -30), (silence + 0.16, -90), (statement - 0.06, -90), (statement - 0.01, 0)))
    hush = db(line((bottom - 0.05, 0), (bottom + 0.5, -14), (bottom + 2.4, -14), (when("rise"), -14), (when("rise") + 0.3, 0)))
    draw = np.zeros_like(clock)                            # each fall draws the air out of the room, and the landing gives it back
    for start, _, end in cues("dive"):
        draw += line((start, 0), (end - 0.03, -4), (end - 0.005, 0)) * (clock >= start) * (clock <= end)
    shut = line((gulp, 0), (gulp + 0.16, 1), (tool - 0.012, 1), (tool - 0.002, 0))
    gone = db(line((gulp, 0), (gulp + 0.12, -5), (gulp + 0.42, -36), (tool - 0.012, -60), (tool - 0.002, 0)))
    over = db(line((LENGTH - 2.2, 0), (LENGTH - 0.9, -14), (LENGTH - 0.05, -90)))   # only the low D goes round

    def apart(group, x, effect):
        marks = [0, *(round(end * SR) for end in silences(group)), len(x)]
        return np.concatenate([effect(x[a:b]) for a, b in zip(marks, marks[1:])])

    def answers_to(group, x, answer):
        return apart(group, x, lambda y: wet(y, answer, group == "floor"))

    groups, parts = {}, {}
    for name, (fader, near, far, again, dip, group) in MIX.items():
        x = played[name] * db(fader + HEAD)
        if dip:
            x *= dips ** (dip * 4.0)
        if group not in groups:
            groups[group] = [np.zeros_like(x) for _ in range(3)]
        if again > OFF:
            x = x + apart(group, x * db(again), lambda y: echo(y, 0.75 * BEAT))
        parts[name] = x
        dry, one, two = groups[group]
        dry += x
        if near > OFF:
            one += x * db(near)
        if far > OFF:
            two += x * db(far)
    with ThreadPoolExecutor(4) as pool:
        answers = {g: [pool.submit(answers_to, g, x, answer) for x, answer in zip(three[1:], (small, hall)) if x.any()] for g, three in groups.items()}
    done = {}
    for group, (dry, _, _) in groups.items():
        x = sum([a.result() for a in answers[group]], dry)
        if group != "floor":
            x *= fine(over)
        if group in ("world", "notes"):
            x *= fine(still * db(draw))
        if group == "world":
            x *= fine(hush)
        if silences(group):                                # the pupil swallows it: darker, then gone
            a, b = round((gulp - 0.1) * SR), round((tool + 0.1) * SR)
            dark = band(x[a:b], None, 240, 2)
            u = fine(shut)[a:b]
            x[a:b] = x[a:b] * (1 - u) + dark * u
            x *= fine(gone)
        done[group] = x
    effects = done.pop(EFFECTS)
    return sum(done.values()), effects, parts


def master(x, target=-14.0):
    """Rumble out, the low end in the middle, a little glue, a little tape, and the limiter."""
    x = tone(x, MASTER_TONE, MASTER_SIDE)
    x = x * db(-17.0 - loudness(x))
    some = SR // 10                                        # what lies beyond the ends is the other end, or a loop would tick
    x, held = glue(np.concatenate([x[-some:], x, x[:some]]))
    y, gain = finish(x, target)
    y = y[some:-some]
    print(f"glue {held.min():.1f} dB at most, limiter {20 * np.log10(gain.min()):.1f} dB at most, {100 * (gain < db(-0.5)).mean():.1f}% of the time over 0.5 dB")
    return y


def main():
    begun = time.time()
    low()
    air()
    held()
    arrivals()
    chords()
    turning()
    beats = rhythm()
    dives()
    picture()
    played = perform()
    print(f"played in {time.time() - begun:.1f} s")
    music, effects, parts = mix(beats, played)
    print(f"mixed in {time.time() - begun:.1f} s")
    final = master(music + effects)
    OUT.mkdir(parents=True, exist_ok=True)
    assert max(np.abs(music).max(), np.abs(effects).max()) < 0.99, "a stem clips: lower HEAD"
    for name, x in (("score", final), ("music", music), ("effects", effects)):
        assert len(x) == round(LENGTH * SR)
        soundfile.write(OUT / f"{name}.wav", x, SR, subtype="PCM_24")
    if "--parts" in sys.argv:
        (OUT / "parts").mkdir(exist_ok=True)
        for name, x in parts.items():
            np.save(OUT / f"parts/{name}.npy", x.astype(np.float32))
    forget()
    print(f"{loudness(final):.2f} LUFS, {true_peak(final):.2f} dBTP, {time.time() - begun:.1f} s in all")


if __name__ == "__main__":
    main()
