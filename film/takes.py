#!/usr/bin/env python3
"""The takes of the film. Each is a real program that a script operates, and its times are those of the film.

    build/film/py/bin/python film/takes.py [NAME...]        FILM_PROVED=1 records the programs that Bazel proved

A take is saved more than once if the camera comes close: whole, and as a close picture of a part.
"""
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from record import HOME, RATE, Take

SOURCE = HOME / "build/film/source/The source of Brille.md"
EYE = HOME / "film/source/Snake eye.iris"


class Shot(Take):
    """A take whose steps are placed by the film's own time. Frame 0 is the film's second `begin`."""
    def __init__(self, begin, *a, **k):
        super().__init__(*a, **k)
        self.begin = begin

    def at(self, second):
        """Waits until this moment of the film."""
        due = round((second - self.begin) * RATE) - len(self.track)
        assert due >= 0, f"{self.name}: {-due} frames late at {second}"
        return self.frame(due)

    def number(self, second):
        return round((second - self.begin) * RATE)

    def tap(self, second):
        """A click whose release, which is what counts, falls on this moment."""
        return self.at(second - 0.0667).press().at(second).release()

    def by(self, second, seconds, *where, **how):
        """A glide that ends at this moment, 5 frames before a tap at `second`."""
        end = second - 5 / RATE
        self.at(end - seconds)
        return self.to(where[0], seconds, **how) if len(where) == 1 else self.glide(*where, seconds, **how)

    def last(self, crop, into, second=None):
        """The last frame once more, as a close picture, or the one at a second from which on nothing changes."""
        at = len(self.track) - 1 if second is None else self.number(second)
        return self.save(1, (at, at + 1), crop, into)


def gallery(scale):
    t = Shot(7.2, "gallery", "gallery", (960, 540), scale, start=(640, 330)).settle()
    t.by(9.0, 0.7, "updates", at=(0.955, 0.5)).tap(9.0)       # the switch turns on
    t.by(10.2, 0.6, "density/2").tap(10.2)                    # the thumb glides to Roomy
    t.by(11.4, 0.6, "backups/0", at=(0.10, 0.5)).tap(11.4)    # Every hour: the ring that we fall into
    return t.at(11.7).glide(590, 268, 0.5).at(13.2)


def poster(scale):
    """In light colors, so that one sees a window in the eye even where the picture is as small as a thumb."""
    return Shot(0, "poster", "gallery", (960, 540), scale, theme="light", start=(959, 539)).settle().frame(1)


def counter(scale):
    t = Shot(13.2, "counter", "counter", (320, 200), scale, start=(262, 176)).settle()
    t.by(18.0, 0.7, "Add one").tap(18.0).tap(18.6).tap(19.2)
    t.by(20.4, 0.6, "Reset").tap(20.4)
    return t.at(20.6).glide(84, 176, 0.4).at(21.6)


def tally(scale):
    # The window is higher than the frame is wide for, so that there is empty sheet below the numbers for the caption.
    t = Shot(21.6, "tally", "tally", (1280, 900), scale, scene="budget", theme="light", start=(520, 520)).settle()
    x, y, _, _ = t.where("sheet")
    t.by(23.4, 0.8, x + 299, y + 403)                         # Repairs, February: 5,400
    t.at(23.4).press().at(23.4667).release()                  # Tally selects a cell when the button goes down
    t.at(24.0).step("type 4").at(24.3).step("type 0").at(24.6).step("type 0")
    t.at(24.7).glide(332, 604, 0.4)                           # beside the total that changes
    return t.at(25.2).step("key Enter").at(27.6)


def recto(scale):
    t = Shot(27.6, "recto", "recto", (1280, 720), scale, theme="light", files=[SOURCE], start=(1100, 420)).settle()
    t.at(29.4).step("key ctrl+f")
    for second, letter in zip((30.0, 30.3, 30.6, 30.9, 31.2, 31.5), "unsafe"):
        t.at(second).step(f"type {letter}")
    return t.at(32.4)                                         # nothing changes after this


def helix(scale, scene="finest50k"):
    """The scene finest50k draws each frame as finely as an exported picture, however long that takes."""
    t = Shot(38.4, "helix", "helix", (1280, 720), scale, scene=scene, start=(1262, 700))
    t.at(40.8)
    count = round(4.2 * RATE)
    for i in range(count):                                    # the wheel, gently at first
        if i == 5:
            t.place(640, 384)                                 # after the first turn, so that no atom shows its name
        t.lines.append(f"scroll 0 {-9.0 * ((i + 1) / count) ** 1.6:.3f}")
        t.frame()
    t.step("key Space").at(45.4).step("settle")               # the turning stops, and a large picture gets as fine
    return t.at(45.6)


def sidewinder(scale):
    t = Shot(45.6, "sidewinder", "sidewinder", (1600, 720), scale, scene="start", start=(1590, 712))
    t.at(46.2).step("hold Space").at(46.8).step("release Space")
    return t.at(50.4)


def iris(scale):
    """The scene whole-first only lifts the time limit, so that each frame shows the finished picture and no draft."""
    t = Shot(50.4, "iris", "iris", (1280, 720), scale, scene="whole-first", start=(700, 640))
    t.step("key ctrl+o", "wait 0.3", f"type {EYE}", "key Enter", "wait 0.5",
           "drag split/side -290 0", "wait 0.3", "drag split/preview 0 40", "wait 0.3", "key f", "wait 0.5",
           "point sheet 301 268", "down", "up", "wait 0.5", "key p", f"move {t.x} {t.y}", "wait 0.3")
    x, y, w, h = t.where("set/hue")
    middle, by = x + w * 0.5, y + h / 2
    t.by(52.2, 0.7, middle, by).at(52.2).press()
    t.glide(x + w * 0.90, by, 1.2, 0).at(53.7).release()      # to 144 degrees: ice blue
    t.by(54.6, 0.65, x - 88, by).tap(54.6)                    # the name "Hue" sets it back
    x, y, w, h = t.where("look")
    t.at(54.8).glide(x + w * 0.364, y + h * 0.750, 0.4).at(55.2)
    return t.scroll(-1050, 2.4).at(58.2)


# What is saved of each. A close picture has eight pixels for each point, which is the most that a program draws, and that of Helix six.
def save_gallery():
    gallery(4.33333).save(24)                                 # 1:1 in the film
    gallery(8).last((390, 112, 240, 135), "gallery-close")


def save_poster():
    poster(8).save(1)


def save_counter():
    counter(8).save(16)


def save_tally():
    tally(4).save(24)
    tally(8).last((597, 436, 640, 360), "tally-close")


def save_recto():
    t = recto(4)
    t.save(24, (0, t.number(30.2)))
    t = recto(8)
    t.save(24, (t.number(29.4), len(t.track)), (0, 0, 480, 360), "recto-close")


def save_helix():
    helix(3).save(4)


def save_helix_close():
    # Once it has settled it is as fine by itself, and the many frames before that are quicker.
    helix(6, "bench50k").last((0, 0, 1280, 720), "helix-close", 45.4)


def save_sidewinder():
    sidewinder(4).save(20)
    t = sidewinder(8)
    t.save(20, (t.number(48.3), len(t.track)), (314, 192, 640, 360), "sidewinder-close")


def save_iris():
    iris(3).save(4)


EVERY = ("poster", "gallery", "counter", "tally", "recto", "sidewinder", "helix", "helix_close", "iris")

if __name__ == "__main__":
    for name in sys.argv[1:] or EVERY:
        begun = time.time()
        globals()[f"save_{name}"]()
        print(f"{name}: {time.time() - begun:.0f} s", flush=True)
