# Iris

Pictures made by wiring nodes together. Every change shows at once, computed on the CPU in Rattle, with no `unsafe`.

![A planet made of twenty nodes](iris.png)

```sh
brille/tools/build.sh --o3 iris
build/o3/iris
```

It starts with eight pictures to take apart: marble, a planet, a neon sign, a map, a cloth, stained glass, dunes and a mandala.

## How to use it

- **Add a node** with Space or the right button, and type a part of its name. Or drag a wire to an empty place, and only what fits is offered.
- **Wire** by dragging from one socket to another. Gray wires carry one level, amber ones a color, and violet ones a number. Pull a wire off its end to let it go, or drop a node onto it to put the node in between.
- **Settings** of the selected node are on the right. Drag a slider or a number, or click a number to type, also `3/4` or `2*0.3`. A click on the name of a setting sets it back. The small ring beside a setting gives it a socket, so that a Time or a Math node can move it.
- **The preview** shows the output. Double click a node, or press E, to see that one. The wheel zooms in, down to the pixels and their values.
- **Time**: P plays a picture that has a Time node.
- **Files** are short texts that can be read and edited. Export writes a PNG with a longer side of up to 4096 pixels.

F1 lists all keys. L tidies up, F brings everything into view, and Ctrl+Z takes back anything.

## What it doesn't do

- Photos can only be PNG. Their color profiles are ignored.
- An export is opaque: it has red, green and blue, and no opacity.
- Blur, glow, blends and resizing calculate with sRGB values and not with linear light, so what is halfway between two colors is a little darker than light would be. Only the color ramp mixes in OKLab.
- Where a photo is see-through, its color is black. So if its color and its opacity are blurred apart and put together again, it gets a dark rim.
- The export looks like the preview, but for what is finer than two or three pixels of the preview, as a hundred thin stripes are. The small pictures on the nodes show thin lines fainter.
- A picture of hundreds of large nodes needs memory: a zoomed preview of 900 nodes took up to 3.9 GB.
- Escape during the drag of a slider keeps the value. Ctrl+Z takes it back.

## How it works

Pixels are 32-bit floats until they are drawn, and may be below 0 or above 1 on the way. Only some nodes keep them between the two, as Curve and Color ramp do. The screen and a PNG get 8 bits a color, dithered so that slow changes don't show steps. Photos with 16 bits a color keep them.

Each result is kept until something that it depends on changes. Work is cut into bands and split over up to 12 threads. It aims at 7 ms in each frame. What would take longer shows as a draft, a smaller picture, and is finished in the next frames. A draft is made in one go, so with few cores or in a graph of a hundred nodes it can hold a frame for longer.

| | |
|---|---|
| `nodes`, `graph`, `history`, `file`, `disk` | What there is, how it is wired, undo, the text format, and how files are read and written |
| `make`, `adjust`, `space`, `filter`, `combine`, `noise`, `deep` | The nodes' pixels, and photos with 16 bits a color |
| `evaluate`, `work`, `image`, `pack`, `export` | What to compute, on which threads, and into what |
| `sheet`, `place`, `tidy`, `preview`, `inspector`, `palette` | What is seen |

`--scenes` lists states to start in, and `--scene whole-first --bench 5` measures a new 512x512 picture of ten nodes in each frame.
