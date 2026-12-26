# The launch film

76.8 seconds, in which a camera falls into a snake's eye and comes back out. A Rattle program draws every frame with Brille's renderer, on the CPU.

What the apps show are recordings of the real programs, which a script operates frame by frame with a simulated clock. So the film shows what they draw, and says nothing about how fast. Some things are not as in a window.

**The apps**

- Helix and Iris show a coarser picture while something moves, to keep up. So whoever turns the ball of atoms in a window sees it coarser than here. In the film every frame is their finest one (the scenes `finest50k` and `whole-first`).
- That ball isn't a real molecule. It is made up, of 254 ideal helices, to measure Helix with 50,000 atoms.
- The apps were recorded with three to eight pixels for each point, so that they stay sharp when the camera comes close. Most screens have one or two.
- Recto shows every `.rt` file in Brille's `crates/`, and has no "unsafe" in it. The proofs and their definitions are other files, in `crates/*/proofs` and `crates/kernel/specs`, and are not in that document. One of them has the word, in the name of a file of Rattle's library.
- The sounds are the film's. The apps make none.
- "Nearly all of it by Claude", at the end, is about Brille, whose address stands below it. Of the apps in the film, OpenAI's GPT-6.3 Astra wrote the first version of Sidewinder and Google's Gemini Neon that of Helix, and most of their lines are still from these.

**What the film adds**

- The eye, the glow behind the gallery and the one atom that the camera goes to are pictures that the film's own program computes pixel by pixel, in Rattle, as an app can on a canvas. Brille puts them into the frame. For the eye it starts from the iris that Iris drew, and adds the pupil, the clear scale and the light.
- The film draws the pointer, along the path that the script gave the program. It leaves it out in Helix, where it would only stand in the middle.
- The windows have no title bar and no desktop around them. The round corners, the edge and the shadow of some are the film's.
- What moves fast is blurred, as in a camera. In a window it isn't.
- What the camera falls through, such as the 0 of the counter, the words "Not found" and Pip's eyes, the film draws once more as shapes while it is close, since a recording would get soft there.
- Where the film's own words stand on an app, the picture below them is covered or darker. In two of the falls the edges of the frame get darker, too. A little noise in every frame hides the steps of dark gradients.
- On the way back out, Iris and Helix run backwards, and the others stand still. All are dimmed, since so many bright and dark worlds in two seconds would flash.

```sh
brille/tools/build.sh --o3 brille/examples/gallery tally recto helix sidewinder iris film/counter film
python3 -m venv build/film/py
build/film/py/bin/pip install numpy scipy pillow soundfile fonttools imageio-ffmpeg
```

Put these fonts into `build/film/fonts/plain`, all under the SIL Open Font License: `InterDisplay-SemiBold.ttf`, `InterDisplay-Medium.ttf`, `Inter-SemiBold.ttf` and `Inter-Medium.ttf` from `extras/ttf` in the release 4.1 of [Inter](https://github.com/rsms/inter), and `JetBrainsMono-Medium.ttf` from `fonts/ttf` in the release 2.304 of [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono).

The recordings take 8 GB of disk, and the pieces of the film in 4K about 30 GB.

Then, each from the root of the repository and in this order:

| Command | What it makes, in `build/film` |
|---|---|
| `python3 film/source/make.py` | the document that Recto shows, from the submodule `brille` as it is |
| `film/source/export-eye.sh "$PWD/film/source/Snake eye without pupil.iris" "$PWD/build/film/clips/iris-plain.png"` | the eye, as Iris exports it |
| `build/film/py/bin/python film/fonts.py` | the fonts, and the outlines of the letters that the camera flies through |
| `build/film/py/bin/python film/takes.py` | the recordings, in about 10 minutes with 32 threads |
| `build/film/py/bin/python film/measure.py` | where the round things are that the camera flies through |
| `build/film/py/bin/python film/score.py` | the music and the sounds |
| `build/film/py/bin/python film/render.py --to 76.8` | every frame in 4K, without loss, as many small pieces. `--draft --audio FILE --out FILE` makes a quick film instead |
| `build/film/py/bin/python film/encode.py` | the finished files, for an upload, for a web page and for a README |
| `build/film/py/bin/python film/flashes.py build/film/out/brille-1080p.mp4` | nothing, but it counts the flashes |

Made again on the same machine, the recordings, the sound and all frames in 4K are the same to the last bit. The finished H.264 files aren't: x264 has a limit on the rate there, and then gives a slightly different file each time.

`FILM_PROVED=1` before the commands that record and draw takes the programs that `brille/tools/bazel.sh build //... @brille//examples/gallery` made, whose proofs were checked. The published film was made that way, from commit `4a04cfb` of this repository: all programs that it shows, and the one that draws it. [What is proved](https://github.com/pb3975/brille/blob/main/docs/proofs.md) is that they are memory safe.

- [src/shots.rt](src/shots.rt) is the camera and all shots, [src/eye.rt](src/eye.rt) the eye, and [takes.py](takes.py) what the apps are told to do. [score.py](score.py) is the music as a program, and [sound.py](sound.py) its instruments.
- `build/o3/film --still 33.5 --out a.png` draws one moment, `--still -1` the thumbnail, and `film/sheet.py` puts many moments onto one sheet.
