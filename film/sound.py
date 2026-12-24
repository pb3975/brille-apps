"""Instruments, rooms and the master for the film, all made from arithmetic: no samples, so nothing to license.

Every sound is stereo, 48 kHz, and the same on each run: its small differences come from the seed that it gets.
"""
import functools
import hashlib
import inspect
import threading
import types
from pathlib import Path

import numpy as np
from scipy.fft import irfft, rfft
from scipy.ndimage import minimum_filter1d
from scipy.signal import butter, lfilter, oaconvolve, resample_poly, sosfilt

SR = 48000
KEPT = Path(__file__).resolve().parent.parent / "build/film/score/cache"
used = set()


def text(make, seen):
    """The source of a function, and of all functions and numbers of this file that it uses."""
    make = inspect.unwrap(make)
    if make in seen:
        return ""
    seen.add(make)
    todo, names = [make.__code__], set()
    while todo:
        code = todo.pop()
        names |= set(code.co_names)
        todo += [c for c in code.co_consts if isinstance(c, types.CodeType)]
    below = [(name, globals().get(name)) for name in sorted(names)]
    numbers = [f"{name} = {value}\n" for name, value in below if isinstance(value, (int, float))]
    return "".join([inspect.getsource(make), *numbers, *(text(f, seen) for _, f in below if isinstance(f, types.FunctionType) and f.__module__ == __name__)])


def kept(make):
    """Keeps the sound in a file, until its instrument or what it plays changes."""
    source = functools.cache(lambda: text(make, set()).encode())

    @functools.wraps(make)
    def get(*a, **k):
        name = hashlib.sha1(source())
        for part in (*a, *sorted(k.items())):
            name.update(part.tobytes() if isinstance(part, np.ndarray) else repr(part).encode())
        path = KEPT / f"{make.__name__}-{name.hexdigest()[:16]}.npy"
        used.add(path)
        if path.exists():
            return np.load(path)
        sound = make(*a, **k).astype(np.float32)             # the same from the file as fresh
        KEPT.mkdir(parents=True, exist_ok=True)
        half = path.with_suffix(f".{threading.get_ident()}")
        with open(half, "wb") as file:
            np.save(file, sound)
        half.replace(path)                                  # so that nobody reads a file that is only half there
        return sound
    return get


def forget():
    """Deletes the kept sounds that this run didn't use."""
    for path in KEPT.glob("*.npy"):
        if path not in used:
            path.unlink()


# Small tools

CONCERT = 439.503                                          # so that the low D, 73.33 Hz, turns 22 times in an eighth note


def note(name):
    """The frequency of a note such as A4 or F#3."""
    step = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}[name[:-1]]
    return CONCERT * 2 ** ((step - 9) / 12 + int(name[-1]) - 4)


def luck(*seed):
    return np.random.default_rng(int.from_bytes(hashlib.sha1(repr(seed).encode()).digest()[:8], "little"))


def seconds(t):
    return np.arange(round(t * SR)) / SR


def db(x):
    return 10 ** (np.asarray(x) / 20)


def band(x, low=None, high=None, order=2):
    kind = "band" if low and high else "low" if high else "high"
    return sosfilt(butter(order, [low, high] if low and high else high or low, kind, fs=SR, output="sos"), x, axis=0)


def edges(x, start=0.002, end=0.01):
    """Round edges, so that nothing starts or stops with a click."""
    x = np.array(x, dtype=float)
    a, b = round(start * SR), round(end * SR)
    column = (-1,) + (1,) * (x.ndim - 1)
    if a:
        x[:a] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)).reshape(column)
    if b:
        x[-b:] *= (0.5 + 0.5 * np.cos(np.pi * (np.arange(b) + 1) / b)).reshape(column)
    return x


def pan(x, where=0.0):
    """From -1 at the left to 1 at the right, equally loud all the way."""
    angle = (np.asarray(where) + 1) * np.pi / 4
    return np.stack([x * np.cos(angle), x * np.sin(angle)], 1)


def turned(x, where):
    """A stereo sound, moved to a side without losing its width."""
    left, right = np.sqrt(np.clip(1 - where, 0, 1)), np.sqrt(np.clip(1 + where, 0, 1))
    return x * np.array([left, right])


def two(tone, other, amount=0.25):
    """A tone in the middle, and its twin a hair out of tune around it. The twin all but vanishes in mono, so nothing cancels there.
    Turn the sign of the amount from one partial to the next, or the sound drifts to one side while it rings."""
    return np.stack([tone + amount * other, tone - amount * 0.8 * other], 1)


def wave(levels, size=8192):
    """One period of a sound with these harmonics."""
    at = np.arange(size + 1) / size
    return sum(level * np.sin(2 * np.pi * (k + 1) * at) for k, level in enumerate(levels))


def read(table, phase):
    at = (phase % 1.0) * (len(table) - 1)
    i = at.astype(np.int32)
    return table[i] + (table[i + 1] - table[i]) * (at - i)


# Notes

# The first partials of all instruments start with the phase 0, as the low D does on each beat. So notes that fall together add up, and
# never cancel each other.

@kept
def felt(name, velocity=0.6, length=7.0, seed=0, damp=0.4):
    """A piano with felt between hammer and strings: few overtones, two strings a hair apart, a tail in two speeds.
    The damper falls onto it at the end, within `damp` seconds."""
    f, r, t = note(name), luck("felt", name, seed), seconds(length)
    stiff = 1.6e-4 * (f / 150) ** 1.1
    soft = (600 + 1500 * velocity) * (f / 220) ** 0.35       # where the felt swallows the overtones
    steep = np.clip(0.5 + 0.42 * np.log2(f / 73), 0.35, 1.55)
    out, power, turn = np.zeros((len(t), 2)), 0.0, r.choice([-1, 1])
    for k in range(1, 26):
        g = f * k * np.sqrt(1 + stiff * k * k)
        if g > 9000:
            break
        level = (abs(np.sin(np.pi * k * 0.137)) + 0.12) / k ** steep * np.exp(-g / soft) * db(r.normal(0, 1.0) * (k > 1))
        power += level ** 2
        quick = np.clip(1.5 * (200 / g) ** 0.6, 0.04, 2.2)
        fall = 0.76 * np.exp(-t / quick) + 0.24 * np.exp(-t / (quick * 3.4))
        start, off = r.uniform(0, 2 * np.pi) if k > 3 else 0, 2 ** (r.uniform(0.7, 1.5) * r.choice([-1, 1]) / 1200)
        own = two(np.sin(2 * np.pi * g * t + start), np.sin(2 * np.pi * g * off * t + r.uniform(0, 2 * np.pi)), 0.24 * turn * (-1) ** k)
        out += (level * fall)[:, None] * own * (1 + 0.12 * r.uniform(-1, 1) * np.array([1, -1]) * (k > 2))
    thump = band(r.normal(size=len(t)), 90, 420) * np.exp(-t / 0.014) * 0.35 + band(r.normal(size=len(t)), 900, 3600) * np.exp(-t / 0.006) * 0.10
    return edges(out / power ** 0.5 * 0.32 + thump[:, None] * 0.25 * velocity, 0.0018 if f < 260 else 0.003, damp) * velocity


@kept
def glass(name, velocity=0.6, length=4.0, soft=0.004, seed=0):
    """A small glass bell. With a longer `soft` it is rubbed, not struck."""
    f, r, t = note(name), luck("glass", name, seed), seconds(length)
    out, slow, turn = np.zeros((len(t), 2)), (880 / f) ** 0.45, r.choice([-1, 1])
    for ratio, level, fall in [(1, 1.0, 0.85), (2.003, 0.13, 0.5), (3.01, 0.06, 0.25), (4.17, 0.10 * velocity, 0.07), (6.9, 0.04 * velocity, 0.03)]:
        g, turn = f * ratio, -turn
        if g > 11000 or (soft > 0.01 and ratio > 3.5):
            continue
        start, off = 0 if ratio == 1 else r.uniform(0, 6), 2 ** (r.uniform(1.5, 3.0) / 1200)
        out += level * two(np.sin(2 * np.pi * g * t + start), np.sin(2 * np.pi * g * off * t + r.uniform(0, 6)), 0.24 * turn) * np.exp(-t / (fall * slow))[:, None]
    return edges(out * 0.6, soft, 0.4) * velocity


@kept
def gleam(name, velocity=0.6, length=3.5, seed=0):
    """A wet finger on the rim of a glass: its tone comes and goes with the friction, and breathes."""
    f, r, n = note(name), luck("gleam", name, seed), round(length * SR)
    t, slow = np.arange(n) / SR, (880 / f) ** 0.4
    out = np.zeros((n, 2))
    for ratio, level, narrow in ((1, 1.0, 45), (2.004, 0.16, 40), (3.01, 0.05, 30)):
        for side in range(2):
            x = band(r.normal(size=n + SR), f * ratio * (1 - 0.5 / narrow), f * ratio * (1 + 0.5 / narrow), 1)[SR:]
            tone = np.sin(2 * np.pi * f * ratio * t + (0 if ratio == 1 else r.uniform(0, 6)) + 0.5 * np.sin(2 * np.pi * r.uniform(0.6, 1.1) * t + r.uniform(0, 6)))
            out[:, side] += level * (0.62 * tone + 0.36 * x / x.std())
    air = band(np.stack([r.normal(size=n), r.normal(size=n)], 1), 4200, 9500) * 0.05
    return edges((out + air) * (np.exp(-t / (1.05 * slow)))[:, None] * 0.5, 0.16, 0.6) * velocity


@kept
def pulse(name, velocity=0.6, open=1400.0, fall=0.20, seed=0):
    """A short, muted synthetic pluck. Its filter closes while it dies away."""
    f, r, t = note(name), luck("pulse", name, seed), seconds(max(0.5, fall * 4.5))
    cut = 260 + (open * (0.5 + 0.5 * velocity) - 260) * np.exp(-t / 0.055) + f * 0.8
    out = np.zeros((len(t), 2))
    for k in range(1, int(min(28, 6500 / f)) + 1):
        level = 1 / k / np.sqrt(1 + (k * f / cut) ** 4)
        start = r.uniform(0, 2 * np.pi) if k > 2 else 0
        out += two(level * np.sin(2 * np.pi * f * k * t + start), level * np.sin(2 * np.pi * f * k * 1.004 * t + r.uniform(0, 6)), 0.40 * (-1) ** k)
    return edges(out * np.exp(-t / fall)[:, None], 0.0025, 0.08) * velocity * 0.55


@kept
def bass(name, velocity=0.7, length=0.55):
    """The low D as a pulse: round, in the middle, with just enough overtones for small speakers."""
    f, t = note(name), seconds(length)
    cut = 150 + 480 * velocity * np.exp(-t / 0.07)
    out = sum(np.sin(2 * np.pi * f * k * t) / k ** 0.8 / np.sqrt(1 + (k * f / cut) ** 4) for k in range(1, 13))
    out = np.tanh(out * 1.5 * np.exp(-t / (length * 0.45))) / 1.5
    return pan(edges(band(out, None, 1100, 1), 0.005, 0.09) * velocity * 0.8)


def tables(f, dark, light):
    count = max(3, int(min(80, 13000 / f)))
    return [wave([1 / k / (1 + (k * f / cut) ** 2) for k in range(1, count + 1)]) for cut in (dark, light)]


@kept
def voice(freq, level, light, seed=0, count=7, spread=6.5, wide=0.85, steady=None, rate=200):
    """One held note of the pad: strings a little out of tune with each other. Its pitch, level and light are tracks.
    With `steady`, a phase, its leading string keeps in step with the low D, which holds the same note among its overtones."""
    n = round((len(freq) - 1) * SR / rate)
    at, steps = np.arange(n) * (rate / SR), np.arange(len(freq))
    r, t = luck("voice", seed), np.arange(n) / SR
    f, sees, on = (np.interp(at, steps, track) for track in (freq, light, level))
    dark, bright = tables(float(np.median(f)), 420, 4200)
    middle, side = np.zeros(n), np.zeros(n)
    for place in np.linspace(-1, 1, count):
        cents = place * spread + r.normal(0, 0.5) + 1.4 * np.sin(2 * np.pi * r.uniform(0.07, 0.23) * t + r.uniform(0, 6))
        first = r.uniform(0, 1)
        if place == 0 and steady is not None:
            cents, first = 0, steady
        phase = np.cumsum(f * (1 + cents * 5.78e-4)) / SR + first
        one = read(dark, phase) * (1 - sees) + read(bright, phase) * sees
        if place == 0:                                      # one leads, or the note would come and go
            middle += one * 0.95
        elif abs(place) < 0.5:
            middle += one * 0.16
        else:                                               # what one ear loses while two strings beat, the other one gets
            side += one * 0.38 * wide
    out = np.stack([middle + side, middle - side], 1) * 0.9
    breath = 1 + 0.10 * np.sin(2 * np.pi * r.uniform(0.09, 0.17) * t + r.uniform(0, 6))
    bow = band(np.stack([r.normal(size=n), r.normal(size=n)], 1), 3000, 9000, 1) * (sees ** 0.5 * 0.018)[:, None]
    return (out + bow) * (on * breath)[:, None] * 0.5


@kept
def drone(length, name="D2"):
    """The one note that never stops. Everything in it turns a whole number of times, so the end runs into the start."""
    turns = 2 * round(note(name) * length / 2)
    u = np.arange(round(length * SR)) / round(length * SR)
    slow = lambda *waves: sum(a * np.sin(2 * np.pi * (n * u + p)) for n, a, p in waves)
    triangle = [1 if k == 1 else 0 if k % 7 == 0 or k % 5 == 0 or k in (11, 13, 17, 19, 22, 23) else 0.24 / (k / 2) if k % 2 == 0 else 1.5 / k ** 2 for k in range(1, 25)]
    shape = lambda cut, first: wave([v * (first if k == 0 else 1) / (1 + ((k + 1) * turns / length / cut) ** 2) for k, v in enumerate(triangle)])
    sees = np.clip(0.42 + slow((5, 0.20, 0.0), (8, 0.14, 0.3), (13, 0.08, 0.7)), 0, 1)
    middle = read(shape(150, 1), u * turns) * (1 - sees) + read(shape(620, 1), u * turns) * sees
    out = np.stack([middle, middle], 1)
    for side, off in ((0, 11), (1, -8)):                   # two more, a hair apart, that beat about once in 7 s
        one = read(shape(190, 0.10), u * (turns + off)) * (1 - sees) + read(shape(900, 0.10), u * (turns + off)) * sees
        out[:, side] += one * 1.25
        out[:, 1 - side] += one * 0.25
    out += (0.42 * np.sin(2 * np.pi * turns / 2 * u))[:, None]
    return np.tanh(out * 0.9) / 0.9 * 0.5


@kept
def overtones(length, name="D2"):
    """What rings in the low D when one listens closely: octaves and fifths of it that come and go. It also runs into itself."""
    turns = 2 * round(note(name) * length / 2)
    u, r = np.arange(round(length * SR)) / round(length * SR), luck("overtones")
    out = np.zeros((len(u), 2))
    for k, level in ((4, 1.0), (6, 0.62), (8, 0.42), (12, 0.20), (16, 0.10), (24, 0.03)):
        for side in range(2):
            slow = sum(np.sin(2 * np.pi * (n * u + r.uniform())) for n in r.choice(np.arange(5, 19), 2, replace=False)) / 2
            other = np.sin(2 * np.pi * (u * (k * turns + r.choice([-1, 1]) * r.integers(12, 26)) + r.uniform()))
            out[:, side] += level * (0.7 + 0.3 * slow) * (np.sin(2 * np.pi * k * turns * u) + 0.35 * other)
    return out * 0.2


@kept
def wind(names, length, narrow=160.0, seed=0):
    """Air that sings: noise through a sharp filter at each of these notes, like a finger on a glass."""
    r, n = luck("wind", names, seed), round(length * SR)
    out = np.zeros((n, 2))
    for name in names:
        f = note(name)
        for side in range(2):
            x = r.normal(size=n)
            for _ in range(2):
                x = band(x, f * (1 - 0.5 / narrow), f * (1 + 0.5 / narrow), 1)
            out[:, side] += x / x.std() * (440 / f) ** 0.5
    return edges(out * 0.1, 0.3, 0.3)


# Drums

@kept
def kick(velocity=1.0, name="D2", length=0.5, wood=0.4):
    """A soft drum. It falls onto the low D itself and is in step with it after two turns, so that drum, bass and low D are one.
    On any other note near it, the two would flutter for as long as the drum rings."""
    t = seconds(length)
    sweep = note(name) + 69.5 * np.exp(-t / 0.021) + 120 * np.exp(-t / 0.0045)
    body = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * (np.exp(-t / 0.15) + 0.25 * np.exp(-t / 0.03))
    skin = band(luck("kick").normal(size=len(t)), 700, 2400) * np.exp(-t / 0.004) * 0.10
    knock = wood * np.sin(2 * np.pi * 2 * np.cumsum(note("D3") * (1 + 0.25 * np.exp(-t / 0.006))) / SR) * np.exp(-t / 0.022)   # what small speakers hear of it
    return pan(edges(np.tanh((body + skin + knock) * 1.25) / 1.25, 0.0012, 0.12)) * velocity * 0.9


def stroke(r, velocity, bright=1.0):
    """The tail swings once, and hollow rings of horn hit each other within a few milliseconds."""
    out = np.zeros((round(0.034 * SR), 2))
    t = seconds(0.010)
    side = r.uniform(-0.2, 0.2)
    for _ in range(20):
        start = int(np.clip(r.gamma(2.2, 0.0026), 0, 0.022) * SR)
        one = 0.60 * np.sin(2 * np.pi * r.normal(5200, 1000) * bright * t + r.uniform(0, 6)) * np.exp(-t / 0.0010)
        one += 0.34 * np.sin(2 * np.pi * r.normal(7200, 1200) * bright * t + r.uniform(0, 6)) * np.exp(-t / 0.0007)
        one += 0.34 * np.sin(2 * np.pi * r.normal(3000, 550) * t + r.uniform(0, 6)) * np.exp(-t / 0.0015)
        one += 0.12 * np.sin(2 * np.pi * r.normal(1300, 120) * t + r.uniform(0, 6)) * np.exp(-t / 0.0025)
        one *= 1 - np.exp(-t / 0.00015)
        out[start : start + len(t)] += pan(one, np.clip(side + r.uniform(-0.5, 0.5), -1, 1)) * r.uniform(0.5, 1.0)
    return np.tanh(out * 0.8) * velocity * 0.9


def horn(x):
    """What a rattle of horn lets through: no hiss above it, and nothing that hurts."""
    return band(band(x, 1100, None, 1), None, 9500, 2)


@kept
def rattle(length, shape, rate=28.0, end=None, seed=0):
    """The rattle, shaken `rate` times a second. `shape` gives its level at even steps from its start to its end."""
    r = luck("rattle", seed)
    out = np.zeros((round((length + 0.05) * SR), 2))
    at, i = 0.0, 0
    while at < length - 0.001:
        level = np.interp(at / length, np.linspace(0, 1, len(shape)), shape)
        one = stroke(r, level * (1.0 if i % 2 == 0 else 0.72) * r.uniform(0.85, 1.1))
        start = round(at * SR)
        out[start : start + len(one)] += one[: len(out) - start]
        i += 1
        at += 1 / (rate + ((end or rate) - rate) * at / length) * r.uniform(0.97, 1.03)
    return edges(horn(out[: round(length * SR)]), 0.0005, 0.004)


BEFORE = 0.034                                             # a shake begins this long before its beat


@kept
def shake(velocity=0.6, seed=0):
    """One shake as a drum: a soft stroke before the beat, the full one on it, and what is left after it."""
    r = luck("shake", seed)
    out = np.zeros((round(0.17 * SR), 2))
    for at, level in ((0.0, 0.26), (BEFORE, 1.0), (BEFORE + 0.034, 0.42), (BEFORE + 0.069, 0.17)):
        one = stroke(r, level * velocity * r.uniform(0.9, 1.1), 0.94 + 0.1 * velocity)
        start = round((at + (0 if at == BEFORE else r.normal(0, 0.0015))) * SR) if at else 0
        out[start : start + len(one)] += one
    return edges(horn(out), 0.001, 0.02)


# What happens in the picture

@kept
def tick(velocity=0.6, seed=0):
    """A button: 4 ms, and a little body below it."""
    r, t = luck("tick", seed), seconds(0.06)
    out = np.sin(2 * np.pi * 2350 * t + 0.4) * np.exp(-t / 0.0016) + 0.45 * np.sin(2 * np.pi * 3650 * t) * np.exp(-t / 0.0009)
    out += 0.65 * np.sin(2 * np.pi * 587 * t) * np.exp(-t / 0.0075) + 0.3 * band(r.normal(size=len(t)), 1500, 5500) * np.exp(-t / 0.0012)
    return pan(edges(band(out, None, 7500), 0.0003, 0.02)) * velocity * 0.5


@kept
def tap(name, velocity=0.6, seed=0):
    """A key: a small bar of wood, damped by the finger that strikes it."""
    f, r, t = note(name), luck("tap", name, seed), seconds(0.35)
    out = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.055) + 0.30 * np.sin(2 * np.pi * f * 3.93 * t + 0.2) * np.exp(-t / 0.014)
    out += 0.10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / 0.004) * (f * 9.2 < 9000)
    out += 0.35 * np.sin(2 * np.pi * r.uniform(205, 225) * t) * np.exp(-t / 0.016)
    knock = band(r.normal(size=len(t)), 600, 2600) * np.exp(-t / 0.0035)
    return pan(edges(np.tanh(out + 0.5 * knock), 0.0006, 0.08)) * velocity * 0.5


@kept
def breath(velocity=0.6, seed=0, before=0.24, after=0.17):
    """Something large and soft passes close by. Its middle is `before` seconds after its start."""
    r, t = luck("breath", seed), seconds(before + after)
    u = (t - before) / np.where(t < before, before, after)
    shape = np.cos(np.pi / 2 * np.clip(np.abs(u), 0, 1)) ** 2
    shape = np.where(t < before, shape ** 1.6, shape)
    x = np.stack([r.normal(size=len(t)), r.normal(size=len(t))], 1)
    x = x * 0.5 + x.mean(1, keepdims=True) * 0.8
    out = sum(band(x, f * 0.8, f * 1.25, 1) * w for f, w in ((147, 0.9), (220, 1.0), (330, 0.7), (520, 0.35)))
    tone = np.sin(2 * np.pi * np.cumsum(note("D3") * (1 - 0.03 * np.tanh((t - before) / 0.08))) / SR) * 0.3
    return edges((band(out, None, 700) + tone[:, None]) * shape[:, None], 0.01, 0.02) * velocity * 0.5


@kept
def swell(length, name, seed=0, end=0.007):
    """The low breath before an arrival, which it leaves to silence at once: the low D that opens, and its new note backwards."""
    r, t = luck("swell", seed), seconds(length)
    u = t / length
    rise = u ** 2.1 * (0.3 + 0.7 * u)
    sees = u ** 2.2
    out = np.zeros((len(t), 2))
    for f, level in ((note("D2"), 0.30), (note("A2"), 0.24), (note("D3"), 0.8), (note("A3"), 0.40)):
        dark, bright = tables(f, 160, 1100)
        for side in range(2):
            for cents in (0, 0) if f < 100 else (-5, 4):   # the lowest one is the low D itself, and in step with it
                phase = f * 2 ** ((cents + side * 1.7 * (f > 100)) / 1200) * t + (r.uniform(0, 1) if f > 100 else 0)
                one = (read(dark, phase) * (1 - sees) + read(bright, phase) * sees) * level * 0.5
                keep = 0.1 if f > 100 else 0.8              # the low end stays in the middle
                out[:, side] += one
                out[:, 1 - side] += one * keep
    air = np.stack([r.normal(size=len(t)), r.normal(size=len(t))], 1)
    air = band(air, 110, 420) * (1 - sees)[:, None] + band(air, 160, 1100) * sees[:, None]
    back = felt(name, 0.75, max(2.0, length + 0.5))[: len(t)][::-1]
    x = out * 0.32 * rise[:, None] + air * 0.22 * (rise * u)[:, None] + back * 0.28 * (u ** 1.5)[:, None]
    return edges(x, 0.02, end) * 0.8


# Space

class Bus:
    """A stereo track as long as the film."""

    def __init__(self, length):
        self.x = np.zeros((round(length * SR), 2))

    def add(self, at, sound, gain=1.0, where=0.0):
        start = round(at * SR)
        if where:
            sound = turned(sound, where)
        if start < 0:
            sound, start = sound[-start:], 0
        end = min(len(self.x), start + len(sound))
        if end > start:
            self.x[start:end] += sound[: end - start] * gain
        return self


@kept
def room(times, before=0.012, build=0.02, early=0, seed=0):
    """What a room answers: noise that dies away in each octave from 125 Hz to 8 kHz in its own time.
    What goes in between 250 and 2000 Hz comes back as strong as it was, the rest weaker."""
    r = luck("room", seed)
    n = round((before + max(times) * 1.05) * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    middle = r.normal(size=n)
    for i, (time, gain) in enumerate(zip(times, (-7, -1.5, 0, 0, -1.2, -2.8, -6))):
        f = 125 * 2 ** i
        own = np.stack([r.normal(size=n), r.normal(size=n)], 1)
        same = np.clip(1.1 - 0.35 * i, 0, 1)                # the low end answers from the middle
        x = band(middle[:, None] * same + own * np.sqrt(1 - same ** 2), f / 2 ** 0.5, f * 2 ** 0.5, 2) * (np.exp(-6.91 * t / time) * (1 - np.exp(-t / build)))[:, None]
        if i == 3:                                         # the nearest walls
            for k in range(early):
                at, side = int((0.004 + 0.034 * (k + r.uniform(0.2, 0.8)) / early) * SR), k % 2
                one = band(np.eye(1, 400)[0], 200, 5200, 1)
                x[at : at + 400, side] += one * 0.05 * (1 - 0.6 * k / early) * r.choice([-1, 1]) * np.sqrt((x ** 2).sum(0).mean()) / 0.05
        # An octave of white noise holds f / SR * 1.41 of its power.
        out += x * db(gain) * np.sqrt(f * 1.414 / SR / (x ** 2).sum(0).mean())
    out = band(out, 150, None, 2)
    return np.concatenate([np.zeros((round(before * SR), 2)), out])


def wet(x, answer, around=False):
    """The room's answer to a track. With `around`, what rings beyond the end is heard at the start, as in a loop."""
    out = np.stack([oaconvolve(x[:, i], answer[:, i]) for i in range(2)], 1)
    if around:
        out[: len(out) - len(x)] += out[len(x) :]
    return out[: len(x)]


def echo(x, time, back=0.42, high=2600.0, times=5):
    """Echoes that change sides and get darker."""
    out, one = np.zeros_like(x), x
    for i in range(1, times + 1):
        one = band(one, 260, high, 1)[:, ::-1] * back
        n = round(time * i * SR)
        out[n:] += one[: len(x) - n]
    return out


def duck(length, hits, depth, back=0.16):
    """A gain that makes room for each beat of the drum. Hits are (second, how hard)."""
    t = np.arange(round(length * SR)) / SR
    out = np.zeros_like(t)
    for hit, hard in hits:
        i = round((hit - 0.004) * SR)
        u = np.arange(min(len(t) - i, round(back * 7 * SR))) / SR
        out[i : i + len(u)] = np.maximum(out[i : i + len(u)], hard * np.exp(-np.clip(u - 0.03, 0, None) / back) * np.clip(u / 0.008, 0, 1))
    return db(-depth * out)[:, None]


# The master

def weigh(x):
    """The two filters of ITU-R BS.1770."""
    x = lfilter([1.53512485958697, -2.69169619938640, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585], x, axis=0)
    return lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621], x, axis=0)


def levels(x, window=0.4, hop=0.1):
    """The loudness over time, in LUFS."""
    n, h = round(window * SR), round(hop * SR)
    total = np.concatenate([[0], np.cumsum((weigh(x) ** 2).sum(1))])
    at = np.arange(0, len(x) - n + 1, h)
    return -0.691 + 10 * np.log10((total[at + n] - total[at]) / n + 1e-12)


def loudness(x):
    """Integrated loudness after ITU-R BS.1770, in LUFS."""
    level = levels(x)
    power = 10 ** (level / 10)
    gate = 10 * np.log10(power[level > -70].mean()) - 10
    return 10 * np.log10(power[(level > -70) & (level > gate)].mean())


def true_peak(x):
    """The highest peak, also between the samples, in dB."""
    return 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max())


def follow(gain, back):
    """Falls at once and comes back slowly, in steps of 16 samples."""
    low = np.append(gain, np.ones(-len(gain) % 16)).reshape(-1, 16).min(1)
    k, held, out = np.exp(-16 / (back * SR)), 1.0, np.empty(len(low))
    for i, now in enumerate(low):
        held = min(now, 1 - (1 - held) * k)
        out[i] = held
    return np.repeat(out, 16)[: len(gain)]


def round_off(gain, n):
    """The mean over n samples to come, which keeps below the lowest of them."""
    low = minimum_filter1d(gain, 2 * n + 1, mode="nearest")
    total = np.concatenate([[0], np.cumsum(np.pad(low, (n // 2, n - n // 2), mode="edge"))])
    return (total[n:] - total[:-n])[: len(gain)] / n


def glue(x, above=-15.0, ratio=1.6, attack=0.030, back=0.28, knee=8.0):
    """A slow, gentle compressor for the whole mix. Gives the sound and its gain in dB."""
    power = (weigh(x) ** 2).sum(1)
    k = 64
    power = np.append(power, np.zeros(-len(power) % k)).reshape(-1, k).mean(1)
    level, held = 10 * np.log10(power + 1e-10), -80.0
    up, down, out = np.exp(-k / (attack * SR)), np.exp(-k / (back * SR)), np.empty(len(power))
    for i, now in enumerate(level):
        held = now + (held - now) * (up if now > held else down)
        out[i] = held
    over = np.clip(out - above + knee / 2, 0, None)
    over = np.where(over < knee, over ** 2 / (2 * knee), over - knee / 2)
    cut = -over * (1 - 1 / ratio)
    cut = np.interp(np.arange(len(x)), np.arange(len(cut)) * k + k / 2, cut)
    return x * db(cut)[:, None], cut


def finish(x, target, ceiling=-1.8, drive=0.35, ahead=0.004, back=0.14):
    """Tape, very gently, so that the highest peaks get rounder, and a limiter that looks ahead and sees between the samples.
    Turns x up until it reaches the target in LUFS. Gives the sound and the limiter's gain."""
    four, lift = resample_poly(x, 4, 1, axis=0), target - loudness(x)
    for _ in range(3):
        y = four * db(lift)
        square = drive * y * y
        y -= y * square / (1 + 2.2 * square)
        peak = np.abs(y).max(1).reshape(-1, 4).max(1)
        gain = round_off(follow(np.minimum(1.0, db(ceiling) / np.maximum(peak, 1e-9)), back), round(ahead * SR))
        y = resample_poly(y, 1, 4, axis=0) * gain[:, None]
        lift += target - loudness(y)
    return y, gain


def tone(x, whole, side=((20, 0),)):
    """An equalizer: gains in dB at some frequencies, for all of it and for what differs between left and right.
    It moves nothing in time, and what goes over the end comes in at the start, so a loop stays a loop."""
    f = np.log(np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1))
    curve = lambda points: db(np.interp(f, np.log([p[0] for p in points]), [p[1] for p in points]))
    middle, other = rfft((x[:, 0] + x[:, 1]) / 2), rfft((x[:, 0] - x[:, 1]) / 2)
    middle, other = irfft(middle * curve(whole), len(x)), irfft(other * curve(whole) * curve(side), len(x))
    return np.stack([middle + other, middle - other], 1)
