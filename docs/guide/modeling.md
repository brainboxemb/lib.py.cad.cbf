# Modeling guide

Sizes are in millimeters and angles in degrees. Every operation returns a new
shape; the shapes you started with do not change. You can use a shape again, as
`hole` below. So `hole.move(x=15)` on a line of its own does nothing: use the result.

```python
from cbf import Box, Cylinder

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=20)

model = plate - hole - hole.move(x=15)
```

A model file holds only the model. Give the final shape the name `model`. This file
is [examples/plate.py](../../examples/plate.py).

This is the short version. Units, limits and examples of every function are in
[api/](../../api/).

| You write | You get |
| --- | --- |
| `Box(length, width, height)` | a box with its center at the origin |
| `Cylinder(d=8, h=20)` or `Cylinder(r=4, h=20)` | a cylinder along Z with its center at the origin |
| `Cylinder(d=8, h=20, axis=Axis.X)` | the same cylinder along X |
| `a - b` | `a` without the material of `b` |
| `a.copy()` | a shape equal to `a`; optional, for readability |
| `a.move(x=5, z=2)` | `a`, moved from where it is now |
| `a.at(x=15)` | `a` with its origin at (15, 0, 0), wherever it was |
| `a.rotate(x=90)` | `a`, turned around its own origin: around X, then Y, then Z |

## Build a model

From the command line:

```sh
python -m cbf examples/plate.py                       # load and show the model tree
python -m cbf examples/plate.py --backend solidcraft  # build and measure
```

From Python, `Forge` loads the file and holds the backend:

```python
from pathlib import Path

from cbf.backends import SolidCraft
from cbf.forge import Forge

forge = Forge(SolidCraft())
model = forge.load_model("examples/plate.py")
with forge:
    forge.build(model)
    print(forge.measure())
    Path("plate.png").write_bytes(forge.picture())
```

Use `MitCad` or `--backend mitcad` to build the same file in MitCAD.

This version cannot save a design yet, and it has no union or intersection.
