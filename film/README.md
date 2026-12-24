# The launch film

76.8 seconds, in which a camera falls into a snake's eye and comes back out. A Rattle program draws every frame with Brille's renderer, on the CPU.

What the apps show are recordings of the real programs, which a script operates frame by frame with a simulated clock. So the film shows what they draw, and says nothing about how fast. Some things are not as in a window:

- The film draws the pointer, along the path that the script gave the program.
- Helix and Iris show a coarser picture while something moves, to keep up. In the film every frame is their finest one (the scenes `finest50k` and `whole-first`).
- On the way back out, the recordings are dimmed, since so many bright and dark worlds in two seconds would flash.
- What the camera falls through, such as the 0 of the counter, the words "Not found" and Pip's eyes, the film draws once more as shapes while it is close, since a recording would get soft there.
- Folio shows every `.rt` file in Brille's `crates/`, and has no "unsafe" in it. The proofs are other files, in `crates/*/proofs`, and are not in that document.

```sh
brille/tools/build.sh --o3 brille/examples/gallery tally folio helix sidewinder iris film/counter film
python3 -m venv build/film/py
build/film/py/bin/pip install numpy scipy pillow soundfile fonttools imageio-ffmpeg
```

Put these fonts into `build/film/fonts/plain`, all under the SIL Open Font License: `InterDisplay-SemiBold.ttf`, `InterDisplay-Medium.ttf`, `Inter-SemiBold.ttf` and `Inter-Medium.ttf` from `extras/ttf` in the release 4.1 of [Inter](https://github.com/rsms/inter), and `JetBrainsMono-Medium.ttf` from `fonts/ttf` in the release 2.304 of [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono).

The recordings take 8 GB of disk, and the pieces of the film in 4K about 30 GB.

Then, each from the root of the repository and in this order:

| Command | What it makes, in `build/film` |
|---|---|
| `python3 film/source/make.py` | the document that Folio shows, from the submodule `brille` as it is |
| `film/source/export-eye.sh "$PWD/film/source/Snake eye without pupil.iris" "$PWD/build/film/clips/iris-plain.png"` | the eye, as Iris exports it |
| `build/film/py/bin/python film/fonts.py` | the fonts, and the outlines of the letters that the camera flies through |
| `build/film/py/bin/python film/takes.py` | the recordings, in about 10 minutes with 32 threads |
| `build/film/py/bin/python film/measure.py` | where the round things are that the camera flies through |
| `build/film/py/bin/python film/score.py` | the music and the sounds |
| `build/film/py/bin/python film/render.py --to 76.8` | every frame in 4K, without loss, as many small pieces. `--draft --audio FILE --out FILE` makes a quick film instead |
| `build/film/py/bin/python film/encode.py` | the finished files, for an upload and for a web page |
| `build/film/py/bin/python film/flashes.py build/film/out/brille-1080p.mp4` | nothing, but it counts the flashes |

`FILM_PROVED=1` before the commands that record and draw takes the programs that `brille/tools/bazel.sh build //... @brille//examples/gallery` made, whose proofs were checked. The published film was made that way.

- [src/shots.rt](src/shots.rt) is the camera and all shots, [src/eye.rt](src/eye.rt) the eye, and [takes.py](takes.py) what the apps are told to do. [score.py](score.py) is the music as a program, and [sound.py](sound.py) its instruments.
- `build/o3/film --still 33.5 --out a.png` draws one moment, `--still -1` the thumbnail, and `film/sheet.py` puts many moments onto one sheet.
