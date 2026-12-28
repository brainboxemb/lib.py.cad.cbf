# Modeling guide

Sizes are in millimeters and angles in degrees. Every operation returns a new
shape; the shapes you started with do not change.

```python
from cbf import Axis, Box, Cylinder
from cbf.backends import SolidCraft

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=20)
model = plate - hole - hole.move(x=15)

with SolidCraft() as cad:
    cad.build(model)
    print(cad.measure())
```

Use `MitCad` instead of `SolidCraft` to build the same model in MitCAD.

| You write | You get |
| --- | --- |
| `Box(length, width, height)` | a box with its center at the origin |
| `Cylinder(d=8, h=20)` or `Cylinder(r=4, h=20)` | a cylinder along Z with its center at the origin |
| `Cylinder(d=8, h=20, axis=Axis.X)` | the same cylinder along X |
| `a - b` | `a` without the material of `b` |
| `a.move(x=5, z=2)` | `a`, moved |
| `a.rotate(x=90)` | `a`, turned around its own origin: around X, then Y, then Z |

This version cannot save a design yet, and it has no union or intersection.
