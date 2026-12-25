# Contributing

Reports help most now, above all of these three kinds:

- **A file came back changed or broken** from one of the apps. Say what you did, step by step, and attach the file if you may. The apps were tried with files that other programs made, but never beside Word or Excel themselves.
- **Something doesn't work on your desktop.** Say which desktop and window manager you have, at which scale, and which keyboard layout. A picture helps. If it is wrong in several apps, it is most likely [Brille](https://github.com/pb3975/brille/issues).
- **A claim in a README is wrong**, or something that an app can't do isn't said there.

For a bug in how something looks or acts, a `--script` that shows it is best, since it does the same on every computer. `--tree` prints what is in a window, and `--help` lists all of this.

For code, read [AGENTS.md](AGENTS.md) first. It has the layout, the commands and the rules. A change is ready when `brille/tools/test.sh` and `tools/window_test.py` pass, and `brille/tools/bazel.sh test //...` proves it. A repair needs a test that fails without it. Before you start on something large, open an issue and ask.

AIs wrote nearly all of this code: Claude most of it, and GPT-6.3 Astra and Gemini Neon the first versions of Sidewinder and Helix. Tests, proofs and reviews check it. If you send code that an AI wrote, say so, and check it yourself first.

What you send is under the [Apache License 2.0](LICENSE), like the rest.
