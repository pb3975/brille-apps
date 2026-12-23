# Adder

A calculator that keeps numbers exact, shows the result while you type, and draws graphs.

![Adder's four modes](adder.png)

```
tools/build.sh --o3 apps/adder && build/o3/adder
```

- **Numbers stay exact.** Results are fractions of whole numbers of any size, so `0.1 + 0.2` is 0.3, `1 ÷ 3 × 3` is 1, and `2^200` has all of its 61 digits on the clipboard. What can't be exact, such as `√2`, has 15 digits and says ≈.
- **It reads what people write**: `2πr`, `sin² 30`, `√(3² + 4²)`, `200 + 10%`, `15% of 80`, `5!`, `1,249.50`, `root(32, 5)`. Brackets at the end can be left out. `r = 6.5` keeps a number under a name.
- **The tape** keeps what you worked out. Click a sum or a result to use it again, or press Up.
- **Bits** calculates as a processor does, in words of 8 to 64 bits, signed or not. It shows sixteen, ten, eight and two at once, and each bit can be flipped. Changing the base rewrites what you have typed.
- **Graph** draws up to six curves of `x`. Drag to move and turn the wheel to zoom. Zeros, highest and lowest places, and crossings are marked with their values. Angles are in radians there.

| Key | |
|---|---|
| Enter, Escape | work it out, clear |
| Up, Down | go through earlier sums |
| Ctrl+C | copy the result, if no text is selected |
| Ctrl+1 to Ctrl+4 | the modes |
| Ctrl+L | clear the tape |
| Arrows, +, −, 0 | on a graph: move, zoom, start again |

[whole.rt](src/whole.rt) has the whole numbers, [value.rt](src/value.rt) the fractions and how they are written, [expr.rt](src/expr.rt) the parser, [eval.rt](src/eval.rt) what a tree is worth, [graph.rt](src/graph.rt) the curves, and [view.rt](src/view.rt) the window. The `demo`, `scientific`, `programmer`, `graph` and `mistake` scenes show each part.
