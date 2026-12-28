# Modeling guide

A *solid* is a 3D shape. Everything on this page makes or changes a solid.

Sizes are in millimeters and angles in degrees. Every operation returns a new
shape; the shapes you started with do not change. You can use a shape again, as
`hole` below. So `hole.move(x=15)` on a line of its own does nothing: use the result.

```python
from cbf import Box, Cylinder

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=20)

model = plate - hole - hole.move(x=15)
```

A model file holds only the model; the examples also have a small header for the
overview. Give the final shape the name `model`. This file
is [examples/solid/operations/plate.py](../../examples/solid/operations/plate.py).

This is the short version. Units, limits and examples of every function are in
[api/](../../api/).

| You write | You get |
| --- | --- |
| `Box(length, width, height)` | a box with its center at the origin |
| `Cylinder(d=8, h=20)` or `Cylinder(r=4, h=20)` | a cylinder along Z with its center at the origin |
| `Cylinder(d=8, h=20, axis=Axis.X)` | the same cylinder along X |
| `Sphere(d=20)` or `Sphere(r=10)` | a sphere with its center at the origin |
| `Cone(d=40, h=30)` | a cone with a point, with the middle of its height at the origin |
| `Cone(d=40, top_d=20, h=30)` | the same cone without its point |
| `Torus(major=30, minor=5)` | a ring around Z, as thick as 2 x 5 mm |
| `Box(60, 40, 10, anchor=Anchor.BOTTOM)` | a box that stands on the origin; works for every basic shape |
| `a - b` | `a` without the material of `b` |
| `a + b` | the material of both; they do not have to touch |
| `a & b` | only the material that both have |
| `a.copy()` | a shape equal to `a`; optional, for readability |
| `a.move(x=5, z=2)` | `a`, moved from where it is now |
| `a.at(x=15)` | `a` with its origin at (15, 0, 0), wherever it was |
| `a.rotate(x=90)` | `a`, turned around its own origin: around X, then Y, then Z |
| `a.fillet(2, edges)` | `a` with the chosen edges round |
| `a.chamfer(1, edges)` | `a` with the chosen edges cut off |

Every basic shape has its middle at the origin, unless you give an `anchor`. See
[where a shape starts](../architecture/origin.md), also for other libraries.

## Choose edges

You choose an edge by the faces beside it. Every basic shape has named faces, such as
`plate.top` and `hole.side`.

```python
from cbf import Axis, Box, Cylinder, Edges

plate = Box(60, 40, 10)
hole = Cylinder(d=16, h=20)

rounded = plate.fillet(6, Edges.along(plate, Axis.Z))  # the four upright edges
drilled = rounded - hole
smooth = drilled.fillet(2, Edges.between(plate.top, hole.side))  # the rim of the hole

model = smooth.chamfer(1, Edges.around(plate.bottom))  # every edge of the bottom
```

- Ask a face of the shape as it is at that moment. `plate.side` is the four flat sides;
  `rounded.side` has the round corners too.
- Only the chosen edges change. With `tangent_chain=True` a fillet goes on along edges that
  run on smoothly.
- When a choice is not certain, you get an error with the line in your model. See
  [how edges are chosen](../architecture/edges.md) for the difficult cases.

## Build a model

From the command line:

```sh
python -m cbf examples/solid/operations/plate.py                       # load and show the model tree
python -m cbf examples/solid/operations/plate.py --backend solidcraft  # build and measure
```

From Python, `Forge` loads the file and holds the backend:

```python
from pathlib import Path

from cbf.backends import SolidCraft
from cbf.forge import Forge

forge = Forge(SolidCraft())
model = forge.load_model("examples/solid/operations/plate.py")
with forge:
    forge.build(model)
    print(forge.measure())
    Path("plate.png").write_bytes(forge.picture())
    forge.save("plate.sc")  # the design; .mitcad with MitCad
    forge.save("plate.step")  # only the shape, for any CAD program
```

Use `MitCad` or `--backend mitcad` to build the same file in MitCAD.

When a cut leaves loose pieces, you get a warning with the line in your model. The model
is still built:

```text
plate.py:9: SeparatePiecesWarning: This solid fell apart into 2 separate pieces.
```
