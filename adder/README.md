# Adder

A calculator that keeps numbers exact, shows the result while you type, and draws graphs.

![Adder's four modes](adder.png)

```
brille/tools/build.sh --o3 adder && build/o3/adder
```

- **Numbers stay exact.** Results are fractions of whole numbers of any size, so `0.1 + 0.2` is 0.3, `1 ÷ 3 × 3` is 1, and `2^200` has all of its 61 digits on the clipboard. What can't be exact, such as `√2`, and all that comes from it, even `√2 × 0`, has up to 15 digits and says ≈. Such a result can go from about 10⁻³⁰⁸ to 10³⁰⁸, and an exact one can have some 12,000 digits. Beyond that it says so, and doesn't show 0. A fraction whose shorter part has more than some 1,200 digits can become ≈ too.
- **≈ is a float.** Functions are computed in double precision, so a difference of two close numbers has fewer right digits: `√(10^20 + 1) − 10^10` is about 0.00000000005, and shows ≈ 0. It is the same with what `mod` leaves of a large number. Angles in radians can go up to 10¹⁰⁰.
- **It reads what people write**: `2πr`, `sin² 30`, `√(3² + 4²)`, `200 + 10%`, `15% of 80`, `5!`, `1,249.50`, `root(32, 5)`. Brackets at the end can be left out. `r = 6.5` keeps a number under a name.
- **The tape** keeps what you worked out. Click a sum or a result to use it again, or press Up. A sum gives the same answer again, whatever has changed since. If a name has another value by now, the value that it had stands in its place, and that goes for `ans` too. If the sum needs the angles, the mode or the word of then, they come back with it.
- **Bits** calculates as a processor does, in words of 8 to 64 bits, signed or not. It shows sixteen, ten, eight and two at once, and each bit can be flipped. Changing the base rewrites what you have typed, and the tape. Only whole numbers can be written in bases other than ten, so there `1.5` becomes 1, and back in base ten it is `1.5` again. What is kept of a number that isn't exact says ≈ here too, and can be the whole number beside the right one: `√(2^62 − 1)` shows ≈ 2,147,483,648 and is a bit less.
- **Graph** draws up to six curves of `x`. Each is what `y` is, so a line such as `x = 3` isn't one. Drag to move and turn the wheel to zoom. Zeros, highest and lowest places, and crossings are marked with their values. Angles are in radians there.

| Key | |
|---|---|
| Enter or =, Escape | work it out, clear. Behind a name, = gives it a value |
| Up, Down | go through earlier sums, and back to what you were typing |
| Ctrl+Z | undo, also what Up, Escape or a click on the tape replaced |
| Ctrl+C | copy the result, if no text is selected |
| Ctrl+1 to Ctrl+4 | the modes |
| Ctrl+L | clear the tape |
| Arrows, +, −, 0 | on a graph: move, zoom, start again |

## How a sum is read

Most of it is as on paper. These are the places where two readings are possible:

| | |
|---|---|
| `6 ÷ 2(1 + 2)` | is 9. A product with no sign is like one with `×`, and goes from the left |
| `sin 2π`, `sin x cos x` | Without brackets, a function takes what is multiplied with no sign, roots too, up to the next function. So the first is sin(2π), and the second a product of two |
| `sin² x`, `sin^2 x` | are the square of sin x. `sin⁻¹` and `sin^-1` are the inverse. There is none for `sinh`, `cosh` and `tanh` |
| `200 + 10%` | is 220. Behind `+` and `−`, a percentage is one of what comes before |
| `2E3`, `2e3`, `2e+3` | are all 2000. The e key puts Euler's number, with a space before it if it has to: `2 e+3` |
| `5 EXP 3` | The EXP key makes one number, so `2 ÷ 5E3` is 0.0004 |
| `log10 5`, `log2 8` | are to base 10 and base 2. By itself `log10` is the logarithm of 10, and `log256` is that of 256. So `log10² 1000` is 9, and `log10²` alone is 2 |
| `1,249.50` | is one number, if the commas are where thousands end. Brackets of `max`, `min`, `gcd`, `lcm`, `root`, `choose` and `arrange` hold several, so there each comma parts two. In `log` and `round`, put a space behind a comma that does |
| `1 000`, `1 1/2` | Two numbers with no sign between them are a mistake, and not a product |
| `−7 mod 2` | is 1, with the sign of the second number. In Bits it is −1, as in a processor |
| `1.4142135623730951…` | The dots say that more digits follow. A result that isn't exact is put into a sum like this, so that the square of √2 is ≈ 2 |
| `x² = 9` | is a mistake too. A name has letters, digits and `_`, and can't be a word that means something, such as `mod` |

[whole.rt](src/whole.rt) has the whole numbers, [value.rt](src/value.rt) the fractions and how they are written, [expr.rt](src/expr.rt) the parser, [eval.rt](src/eval.rt) what a tree is worth, [graph.rt](src/graph.rt) the curves, and [view.rt](src/view.rt) the window. The `demo`, `scientific`, `programmer`, `graph` and `mistake` scenes show each part.
