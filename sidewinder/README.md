# Sidewinder

Play three balls under a canyon moon. Pip watches from the burrow and calls out saves and rewards. The game has no sound.

Hold **Space** to pull the plunger, then release. A short pull can fall back. Use **Z** and **/**, the left and right arrows or the two Shift keys for the flippers. Hold one up to catch the ball. Nudge with **X**, **Up** and **.** Three quick nudges tilt the table and cost the flippers, save and bonus for that ball. **F2** starts over and **F3** pauses or resumes. While a ball is in play, the game also pauses when another window gets the keyboard.

With the pointer, hold the chute or the launch button, then hold either half of the table to flip. The side panel has the other controls.

## Scoring

- Choose a mission with **A** or **D** or the arrows on its card before launch. Progress locks in the choice. Follow the gold lights to the bumpers, drop targets, moon lanes, spinner or den. Clear all five to climb from Hatchling to Canyon king. The second promotion earns an extra ball.
- Clear the red bank to start three-ball play once per ball. Each flip rotates the moon lights. Light all three to raise the end bonus multiplier, up to 5×.
- The first drain within 7.5 seconds of leaving the chute gets a free relaunch. The bonus pays when the last ball drains.
- For one of the best five scores, enter three letters and press **Enter** or use the on-screen keys. With all three there, **F2** and closing the window save it too. The scores live in `$XDG_DATA_HOME/sidewinder/scores` or `~/.local/share/sidewinder/scores`. If that file is damaged, the next score starts a new one, and the old one is kept beside it as `scores.bad`. Headless play uses memory unless `SIDEWINDER_SCORES` names a test file.

## Headless play

Build with `brille/tools/build.sh --o3 sidewinder`. Run `build/o3/sidewinder --bench 5` for automatic play or pass `--script sidewinder/game.script` for two games. Scenes are `start`, `play`, `multiball`, `mission`, `over` and `demo`. For a picture use `--scene play --scale 2 --snap sidewinder.png`.

OpenAI's GPT-6.3 Astra wrote the first version, and three quarters of today's lines are from it. The rest is by Claude.
