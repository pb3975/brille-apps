# Brille apps

Six apps made with [Brille](https://github.com/pb3975/brille), a native UI library for [Rattle](https://github.com/anthropics/rattle), and the film that shows them. Everything in their windows is drawn in Rattle, on the CPU. Each is a single file that needs nothing but an X11 display, and Rattle's prover has checked it for memory safety.

They were made to find out what Brille can't do, and to be used. All of them are new, so keep a copy of the documents that you open with them.

| | |
|---|---|
| [Folio](#folio) | a word processor |
| [Tally](#tally) | a spreadsheet |
| [Adder](#adder) | a calculator |
| [Iris](#iris) | pictures from nodes and wires |
| [Helix](#helix) | molecules in 3D |
| [Sidewinder](#sidewinder) | a pinball table |

## Building

You need x86-64 Linux with AVX2. Brille is a submodule in `brille/`, and its tools build the apps:

```sh
git clone --recurse-submodules https://github.com/pb3975/brille-apps.git && cd brille-apps
```

Then Brille needs Rattle. [Its README](https://github.com/pb3975/brille#setting-up) says how to set that up in `brille/`. If you have it in another clone of Brille already, link it from there: `ln -s /PATH/TO/brille/.toolchain brille/.toolchain`.

| Command | What it does |
|---|---|
| `brille/tools/build.sh --o3 folio` | Builds `build/o3/folio`, optimized, in a few seconds and **with no proofs**. Without `--o3`, it is quicker, and goes to `build/dev` |
| `brille/tools/test.sh` | Runs the tests of all apps, with no proofs. `brille/tools/test.sh folio` runs those of one |
| `brille/tools/bazel.sh test //...` | Proves everything, Brille and Rattle's standard library too, then builds it and runs the tests. `//folio/...` is one app and what is below it. A proved program is at `bazel-bin/folio/folio` |

On 10 threads, the first proof of everything took 10 minutes, and 24 GB of disk in `brille/.toolchain`. After that, only what changed is proved again.

Every app can also run without a window: `--snap FILE.png` makes a picture, `--tree` prints what is shown, `--script FILE` clicks and types, and `--help` lists the rest.

## Folio

[![A report in Folio](folio/folio.png)](folio)

[Folio](folio) is a word processor. It lays out pages as you type, with styles, nested lists, tables, pictures, headers and page numbers, and opens and saves `.docx`, Markdown and plain text.

**How finished:** comments, footnotes, columns, text boxes, charts and marked changes of a Word file aren't kept. Folio names what a file has of these when it opens it. Only pictures in PNG are shown. It was checked with python-docx and with 3,000 real Markdown files, but not in Word itself.

## Tally

[![A budget in Tally](tally/tally.png)](tally)

[Tally](tally) is a spreadsheet with 292 functions, arrays that spill, conditional formats, filters and charts. It opens and saves `.xlsx` and `.csv`, and undoes up to 200 steps.

**How finished:** pivot tables, macros, comments and pictures of an `.xlsx` file aren't kept, and Tally names those that a file has. `LET` and `LAMBDA` aren't there. A computation can't be stopped, and one over whole columns can take minutes. It was checked with Excel's documentation and with Python's libraries, but not in Excel or LibreOffice themselves.

## Adder

[![Adder's four modes](adder/adder.png)](adder)

[Adder](adder) is a calculator that keeps fractions exact, so `0.1 + 0.2` is 0.3 and `1 ÷ 3 × 3` is 1. It shows the result while you type, calculates in bits as a processor does, and draws graphs.

**How finished:** what can't be exact, such as `√2`, has 15 digits and says ≈. In bases other than ten there are only whole numbers. A graph has up to six curves, and each is what `y` is, so a line such as `x = 3` isn't one.

## Iris

[![A planet made of twenty nodes](iris/iris.png)](iris)

[Iris](iris) makes pictures from nodes and wires, and shows every change at once. It starts with eight pictures to take apart, plays those that move, and exports a PNG with a side of up to 4096 pixels.

**How finished:** photos can only be PNG. Large pictures of hundreds of nodes need much memory: a zoomed preview of 900 nodes took up to 3.8 GB.

## Helix

[![A piece of DNA in Helix](helix/helix.png)](helix)

[Helix](helix) turns molecules around in 3D. It opens `.pdb`, `.xyz`, `.sdf` and `.mol` files, has 18 molecules of its own, builds DNA from a sequence, and measures distances and angles.

**How finished:** if a file has no bonds, Helix guesses them from distances, and boron cages lose some. Formula and mass count only the atoms that a file has, and most files of proteins have no hydrogens. In old PDB files, an atom of a ligand can be misread. The largest export needs about 1.6 GB of memory.

## Sidewinder

[![Sidewinder's table](sidewinder/sidewinder.png)](sidewinder)

[Sidewinder](sidewinder) is a pinball table under a canyon moon, with five missions, three-ball play, a tilt, the best five scores and a little rattlesnake called Pip.

**How finished:** it is a whole game, on one table. It has no sound, since Brille has none.

## What is proved

The prover checks that none of these programs has undefined behavior: no access out of bounds and no use after free, for example. It doesn't check that a formula gives the right number or that a file is written as Word wants it. The tests do that, as far as they go. An app can still panic or loop forever. [Brille's README](https://github.com/pb3975/brille#what-is-proved) says more, and programs from `brille/tools/build.sh` carry no guarantee at all.

What Brille can't do, the apps can't either: they need X11 or XWayland, know the letters of most languages of Europe only, and tell screen readers nothing. [This list](https://github.com/pb3975/brille#limits) has the rest.

## What else is here

- [office](office) is what Folio and Tally share: ZIP, XML, menus and tool bars.
- [film](film) is the source of the launch film. A program made with Brille's renderer draws every frame, from recordings of the apps.

The apps were in Brille's own repository at first. Their history came along, so some older commits speak of changes to the library, which are in [Brille's](https://github.com/pb3975/brille).

## License

The apps are under the [Apache License 2.0](LICENSE), as Brille is. If you pass one on, as source or as a program, keep the license and [NOTICE](NOTICE) with it. If you pass on files that you changed, say so in each of them.

Every app embeds [Inter](fonts/OFL-Inter.txt) and [JetBrains Mono](fonts/OFL-JetBrainsMono.txt), and Folio [Literata](fonts/OFL-Literata.txt) too, all under the SIL Open Font License, which must go along with them. A program also contains Rattle's standard library, whose license and notices go along too: see [Brille's README](https://github.com/pb3975/brille#license).
