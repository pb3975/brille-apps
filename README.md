# Brille apps

[![CI](https://github.com/pb3975/brille-apps/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/pb3975/brille-apps/actions/workflows/ci.yml)

Six apps made with [Brille](https://github.com/pb3975/brille), a native UI library for [Rattle](https://github.com/anthropics/rattle), and [the film](https://github.com/pb3975/brille-apps/releases/download/v0.1.0/brille-web.mp4) that shows all but Adder. Everything in their windows is drawn in Rattle, on the CPU. They are for x86-64 Linux, on X11 or XWayland, and each is a single file that needs no other.

What to know first:

- **This is an alpha.** The apps are new, and have only run in test sessions without a screen so far. Keep a copy of the documents that you open with them. Under each app, "How finished" says what it lacks.
- **AIs wrote nearly all of it**, the tests and this text too. It was mostly Claude, by Anthropic, who also make Rattle. OpenAI's GPT-6.3 Astra wrote the first version of Sidewinder, and Google's Gemini Neon that of Helix. Claude went on with both. A person chose what to build and directed it.
- **The proofs are about memory safety.** Rattle's prover checks all of the code for that, and not whether a sum or a file is right. Rattle itself is a research preview, and its README says that it isn't maintained. [What is proved](#what-is-proved) says more.

| | |
|---|---|
| [Recto](#recto) | a word processor |
| [Tally](#tally) | a spreadsheet |
| [Adder](#adder) | a calculator |
| [Iris](#iris) | pictures from nodes and wires |
| [Helix](#helix) | molecules in 3D |
| [Sidewinder](#sidewinder) | a pinball table |

## Trying them

Download all six, with curl or from the [release page](https://github.com/pb3975/brille-apps/releases). These programs are proved, and nothing is installed:

```sh
curl -LO https://github.com/pb3975/brille-apps/releases/download/v0.1.0/brille-apps-0.1.0-x86_64-linux.tar.gz
tar -xzf brille-apps-0.1.0-x86_64-linux.tar.gz
brille-apps-0.1.0-x86_64-linux/brille-sidewinder
```

They need a processor with AVX2, which Intel's Core have since 2013 and all of AMD's Ryzen do. Without it, they end with "Illegal instruction".

## Building them

That takes Bash, git, curl, zstd and a download of 44 MB, which is Rattle's compiler. Brille is a submodule in `brille/`, and its tools build the apps:

```sh
git clone --recurse-submodules https://github.com/pb3975/brille-apps.git && cd brille-apps
brille/tools/get-rattle.sh
brille/tools/build.sh --o3 sidewinder && build/o3/sidewinder
```

If you have Rattle in another clone of Brille already, link it from there instead: `ln -s /PATH/TO/brille/.toolchain brille/.toolchain`. Rattle has no official builds, so we made this compiler ourselves. [Brille's README](https://github.com/pb3975/brille#setting-up) says how, and how you can do that too.

| Command | What it does |
|---|---|
| `brille/tools/build.sh --o3 sidewinder` | Builds `build/o3/sidewinder`, optimized, in a few seconds and **with no proofs**. Without `--o3`, it is quicker, and goes to `build/dev` |
| `brille/tools/test.sh` | Runs the tests of all apps, with no proofs. `brille/tools/test.sh tally` runs those of one |
| `tools/window_test.py` | Opens each app from `build/dev` in a real X11 window, compares every pixel with a run without a window, and closes it. Needs Python, Xvfb and xdotool |
| `brille/tools/bazel.sh test //...` | Proves everything, then builds it and runs the tests. `//helix/...` is one app and what is below it. A proved program is at `bazel-bin/helix/helix` |

Before the last one, `brille/tools/get-rattle.sh --proofs` gets what it needs, 0.5 GB more. It also takes gcc. Proving Helix, and what is below it in Brille, took about a minute on a Ryzen 9 9955HX with 32 threads, and 12 GB of disk. All apps take about 25 minutes on 4 of those threads, and 26 GB. That fits into 16 GB of memory. `brille/tools/bazel.sh clean --expunge` gives most of the disk back.

Every app can also run without a window: `--snap FILE.png` makes a picture, `--tree` prints what is shown, `--script FILE` clicks and types, and `--help` lists the rest. Helix, Recto and Tally open a file that is named after them.

## Recto

[![A report in Recto](recto/recto.png)](recto)

[Recto](recto) is a word processor. It lays out pages as you type, with styles, nested lists, tables, pictures, headers and page numbers, and opens and saves `.docx`, Markdown and plain text.

**How finished:** it can't print or make a PDF, and doesn't check the spelling. Comments, footnotes, columns, text boxes, charts and marked changes of a Word file aren't kept. Recto names what a file has of these when it opens it, and asks before it saves over it. Only pictures in PNG are shown. It was checked with python-docx, with LibreOffice and with 3,000 real Markdown files, but not in Word itself.

## Tally

[![A budget in Tally](tally/tally.png)](tally)

[Tally](tally) is a spreadsheet with 292 functions, arrays that spill, conditional formats, filters and charts. It opens and saves `.xlsx` and `.csv`, and undoes up to 200 steps.

**How finished:** it can't print. Pivot tables, macros, comments and pictures of an `.xlsx` file aren't kept, and neither are its fonts, links, drop-down lists, protection and groups of rows. Tally names what a file has of these when it opens it, and asks before it saves over it. `LET`, `LAMBDA` and tables with names aren't there. A computation can't be stopped, and one over whole columns can take minutes. It was checked with Excel's documentation, with Python's libraries and with LibreOffice, but not in Excel itself.

## Adder

[![Adder's four modes](adder/adder.png)](adder)

[Adder](adder) is a calculator that keeps fractions exact, so `0.1 + 0.2` is 0.3 and `1 ÷ 3 × 3` is 1. It shows the result while you type, calculates in bits as a processor does, and draws graphs.

**How finished:** what can't be exact, such as `√2`, has up to 15 digits and says ≈. In bases other than ten there are only whole numbers. A graph has up to six curves, and each is what `y` is, so a line such as `x = 3` isn't one.

## Iris

[![A planet made of twenty nodes](iris/iris.png)](iris)

[Iris](iris) makes pictures from nodes and wires, and shows every change at once. It starts with eight pictures to take apart, plays those that move, and exports a PNG with a side of up to 4096 pixels.

**How finished:** photos can only be PNG, and an export has no transparency. Colors are blended and blurred as sRGB values, and not in linear light. What takes long to compute shows as a coarser draft first. Large pictures of hundreds of nodes need much memory: a zoomed preview of 900 nodes took up to 3.9 GB.

## Helix

[![A piece of DNA in Helix](helix/helix.png)](helix)

[Helix](helix) turns molecules around in 3D. It opens `.pdb`, `.cif` (mmCIF), `.xyz`, `.sdf` and `.mol` files, has 18 samples of its own, builds DNA from a sequence, and measures distances and angles.

**How finished:** only SDF and MOL files bring double bonds. In all others every bond is a single one, and most are guessed from distances, where boron cages lose some. Of a file with several models only the first is shown, and helices and strands only where the file names them. Formula and mass count only the atoms that a file has, and most files of proteins have no hydrogens. While a molecule turns, it is drawn coarser.

## Sidewinder

[![Sidewinder's table](sidewinder/sidewinder.png)](sidewinder)

[Sidewinder](sidewinder) is a pinball table under a canyon moon, with five missions, three-ball play, a tilt, the best five scores and a little rattlesnake called Pip.

**How finished:** it is a whole game, on one table. It has no sound, since Brille has none.

## What is proved

The prover checks that none of these programs has undefined behavior: no access out of bounds and no use after free, for example. That holds as far as Rattle does, a research preview that isn't security audited, and whose makers say that it has known holes. It says nothing about whether a formula gives the right number, or a file is written as Word wants it. The tests check that, as far as they go. An app can still panic, loop forever, or run out of memory or stack.

[Brille's README](https://github.com/pb3975/brille#what-is-proved) says more. Programs from `brille/tools/build.sh` carry no guarantee at all.

What Brille can't do, the apps can't either: they need X11 or XWayland, know the letters of most languages of Europe only, and tell screen readers nothing. [This list](https://github.com/pb3975/brille#limits) has the rest.

## What else is here

- [office](office) is what Recto and Tally share: ZIP, XML, menus and tool bars.
- [film](film) is the source of the launch film. A program made with Brille's renderer draws every frame, from recordings of the apps. [Its README](film/README.md) says how to make it, and what in it isn't as in a window.

The apps were in Brille's own repository at first. Their history came along, so some older commits speak of changes to the library, which are in [Brille's](https://github.com/pb3975/brille).

## Problems

If something is wrong, please [open an issue](https://github.com/pb3975/brille-apps/issues), or see [SECURITY.md](SECURITY.md) for a hole. If a file came back broken, attach it if you may. [CONTRIBUTING.md](CONTRIBUTING.md) says what else helps.

## License

The apps are under the [Apache License 2.0](LICENSE), as Brille is. If you pass one on, as source or as a program, keep the license and [NOTICE](NOTICE) with it. If you pass on files that you changed, say so in each of them.

Some parts follow the code of others: how letters become pixels and how compressed files are read, both in Brille, the binomial and the Poisson distribution and `ROMAN` in Tally, and three shapes in Iris. NOTICE names them, with their licenses.

Every app embeds [Inter](fonts/OFL-Inter.txt) and [JetBrains Mono](fonts/OFL-JetBrainsMono.txt), and Recto [Literata](fonts/OFL-Literata.txt) too, all under the SIL Open Font License, which must go along with them. A program also contains Rattle's standard library, whose license and notices go along too. A release has all of these in its folder `licenses`.
