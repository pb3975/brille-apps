# Working on the apps

They are made with Brille, which is in `brille/` as a submodule. [Its guide](https://github.com/pb3975/brille/blob/main/docs/guide.md), `brille/docs/guide.md`, says how to write an app, what Rattle's Rust dialect lacks, and how to see and test a window without a display. Read it first, and [its AGENTS.md](https://github.com/pb3975/brille/blob/main/AGENTS.md), `brille/AGENTS.md`, if you change the library.

## Layout

| Path | What it holds |
|---|---|
| `recto` | The word processor |
| `tally` | The spreadsheet |
| `adder` | The calculator |
| `iris` | The node editor for pictures |
| `helix` | The viewer for molecules |
| `sidewinder` | The pinball table |
| `office` | What the word processor and the spreadsheet share: ZIP, XML, menus and tool bars |
| `film` | The source of the launch film. It records the apps, so what changes how they look changes the film |
| `fonts` | The licenses of the embedded fonts |
| `brille` | The library, its tools and, in `.toolchain`, Rattle |

Each app has a README.md that says how to use it and what it doesn't do. Keep that true.

## Commands

All of them run from the root of this repository.

| Command | What it does |
|---|---|
| `brille/tools/get-rattle.sh` | Gets the compiler and its library, for all but proving. With `--proofs`, for proving too |
| `brille/tools/build.sh [--o3] FOLDER...` | Builds `build/dev/NAME`, or `build/o3/NAME`, with no proofs |
| `brille/tools/test.sh [FOLDER]...` | Runs the tests of these folders or of all, with no proofs |
| `tools/window_test.py [NAME]...` | Opens the apps in `build/dev` in a private X11 display, compares each with a run without a window, and closes it |
| `brille/tools/bazel.sh test //...` | Proves everything and runs the tests. `//adder/...` is one app and what is below it |
| `brille/tools/package.sh` | Proves and packs the programs of a release, which are in `tools/packed.txt` |

Several clones can share a toolchain: link `brille/.toolchain` to that of the first.

## CI

`.github/workflows/ci.yml` runs on each push to `main` and on each pull request. One job builds, tests, and opens each app under Xvfb. The others prove all of it, one app each. As long as this repository and Brille are private, the variable `CI_RUNS_ON` keeps them on our own runners, which only serve private repositories, and the secret `BRILLE_TOKEN` lets them read both. Delete both when the repositories become public.

## Another version of Brille

`git -C brille fetch && git -C brille checkout COMMIT`, then commit `brille` with whatever the apps need changed. That commit has to be in Brille's public repository first. If it takes another version of Rattle, move `brille/.toolchain` away and run `brille/tools/get-rattle.sh` again.

## Releases

Change `version` in `MODULE.bazel` and in the download in README.md, commit, run `brille/tools/package.sh`, and put both files from `build/release` in a release named `vVERSION`. The programs are packed as `brille-NAME`, since others have programs named `helix`, for example. The film is only in `v0.1.0`, and both READMEs link to it there. Brille's README also plays a copy of it, an attachment on GitHub that has to be uploaded again if the film changes.

## Rules

- A change is done when the tests pass and Bazel proves it. `brille/tools/build.sh` takes code that can't be proved.
- No `unsafe`, no axioms, no C, and no code from other projects without its license beside it and a line in `NOTICE`. A formula that is known names its source at the code.
- Read files and pastes as if they were made to do harm. A bad one gives an error, never a panic.
- Never lose somebody's data without a word. What a file has and an app can't keep is named when it opens it.
- What an app lacks from the library goes into Brille, if others would need it too.
- Look at the pictures: `--snap`, at a scale of 1 and 2, dark and light, and in a small window.
- Measure before and after a change that is about speed, with a build from `--o3`.
- Texts are in simple English and in whole words, without abbreviations.
