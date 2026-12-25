#!/usr/bin/env python3
"""Opens each app in a private X11 window, checks that it looks just as it does with no window, and closes it. It also
checks what some of them say on the command line, and how they end if nobody reads that.

It needs the apps in build/dev, and Xvfb and xdotool. What it calls is in Brille's own test of a window, which also tries
the pointer, the keyboard and the clipboard, for all apps at once.
"""

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HOME = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "brille/tools"))
import window_test as brille

# A game never stands still until it is over.
SCENES = {"sidewinder": ["--scene", "over"]}

# The status, and a part of what is said.
SAYS = {
    "helix": [(["--help"], 0, "FILE ")],
    "recto": [(["--help"], 0, "FILE ")],
    "tally": [(["--help"], 0, "\nFILE "), (["--help"], 0, "tally --convert FROM TO "), (["--convert", "a.csv"], 2, "tally --convert FROM TO")],
}


def programs():
    """The folder of each app has a picture that is named like it."""
    return sorted(path.parent.name for path in HOME.glob("*/*.png") if path.stem == path.parent.name)


def opens(name, folder, other):
    program = HOME / "build/dev" / name
    command = [program, *SCENES.get(name, [])]
    if not program.exists():
        sys.exit(f"{program} isn't there. brille/tools/build.sh {name} makes it")
    # Neither what somebody saved nor the settings of a desktop are in a picture.
    env = os.environ | {"DISPLAY": brille.DISPLAY, "BRILLE_SCALE": "1", "HOME": str(folder), "XDG_DATA_HOME": str(folder)}
    subprocess.run([*command, "--snap", folder / "want.png"], env=env, check=True)
    window = subprocess.Popen(command, env=env)
    try:
        # Each has its name for a title.
        shown = brille.opened(name.capitalize())
        brille.run("xdotool", "windowfocus", "--sync", shown)
        is_same = brille.same(name, folder, brille.picture(folder / "want.png"))
        other.send_message(int(shown), "WM_DELETE_WINDOW")
        other.atom("sent")
        status = window.wait(5)
        if status:
            print(f"FAILED  closing {name}: status {status}")
        return is_same and status == 0
    finally:
        if window.poll() is None:
            window.kill()


def says(name, folder):
    is_fine = True
    program = HOME / "build/dev" / name
    for words, status, part in SAYS.get(name, []):
        ran = subprocess.run([program, *words], capture_output=True, text=True)
        if ran.returncode != status or part not in ran.stdout + ran.stderr:
            print(f"FAILED  {name} {' '.join(words)}: status {ran.returncode}, and \"{part}\" isn't in what it says")
            is_fine = False
    if name in SAYS:
        is_fine &= brille.ends_quietly(program, "stdout", ["--help"], 141)
    if name == "tally":
        # A cell of a file for Excel can't keep all of this. The file is written even if nobody reads that.
        (folder / "long.csv").write_text("x" * 40000)
        is_fine &= brille.ends_quietly(program, "stderr", ["--convert", str(folder / "long.csv"), str(folder / "long.xlsx")], 0)
        is_fine &= (folder / "long.xlsx").exists()
        is_fine &= brille.ends_quietly(program, "stderr", ["--convert", "a.csv"], 2)
    return is_fine


def main():
    folder = pathlib.Path(tempfile.mkdtemp(prefix="brille-window-"))
    server = brille.serve(folder, "1600x1200")
    try:
        other = brille.Other()
        # Out of all windows, since the pointer is in the picture.
        brille.run("xdotool", "mousemove", "1590", "1190")
        sys.exit(0 if all([opens(name, folder, other) and says(name, folder) for name in sys.argv[1:] or programs()]) else 1)
    finally:
        server.terminate()
        server.wait()
        shutil.rmtree(folder)


if __name__ == "__main__":
    main()
