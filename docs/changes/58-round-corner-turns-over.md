# A round corner can turn over after switching sizes to and fro

**Kind:** a known limit, and no mistake in CBF. SolidCraft itself finds a wrong solution for such a sketch.

**Decision:** CBF does not work around it. Round the corners of the solid instead, see below.

## Smallest example

```python
from cbf import Configuration, Configurations, Outline, Parameter, Plane, Sketch, cadmath

size = Parameter(80)
wall = Parameter(4)
x, z, half = 12.88 + wall, 10.24 + wall, size / 2
with Sketch(Plane.XZ) as drawing:
    (
        Outline(0, 0)
        .line_to(0, half)
        .line_to(x, half, radius=6)
        .line_to(x, z, radius=cadmath.min(10, half - x - 6.25))
        .line_to(half, z, radius=6)
        .line_to(half, 0)
        .close()
    )

model = Configurations(
    drawing.extrude(9),
    Configuration("Medium"),
    Configuration("Small", size=60, wall=2),
)
```

It is a quarter of the center coupler. I could not make it smaller: without the two corners of 6, or when only `size` or
only `wall` changes, it goes right.

## Expected and measured

| Chosen after each other | Expected | SolidCraft 0.77.0 | MitCAD 0.98.0 |
| --- | --- | --- | --- |
| Medium, as built | 9093.94 | 9093.94 | 9093.94 |
| Small | 5696.12 | 5696.12 | 5696.12 |
| Medium again | 9093.94 | **6376.52** | 9093.94 |

The expected volumes are those of a new design with that size, and Medium also calculated by hand.

## Why

`_outline` in `src/cbf/backends/solidcraft/sketches.py` lets SolidCraft make the round corners with
`sketch.fillet`. After that, SolidCraft calculates where each arc goes: it must touch both lines, and have
this radius. More than one arc does that. When the sizes change a lot at once, SolidCraft can end at another one.

This is what the measurements point to; I cannot look inside SolidCraft. It is not the mistake of #57: the order
of the commands that repairs that one makes no difference here.

## What CBPF does

The same, and it goes wrong in the same way: 9093.94, 5696.12 and then 6376.52. The models in CBPF work, because they do
not have such a sketch.

## What to do instead

Draw the outline with sharp corners, and round them on the solid:

```python
with Sketch(Plane.XZ) as drawing:
    (
        Outline(0, 0)
        .line_to(0, half)
        .line_to(x, half, name="end")
        .line_to(x, z, name="side")
        .line_to(half, z, name="top")
        .line_to(half, 0, name="tip")
        .close()
    )

part = drawing.extrude(9)
part = part.fillet(6, Edges.between(part.face("end"), part.face("side")))
part = part.fillet(6, Edges.between(part.face("top"), part.face("tip")))
part = part.fillet(cadmath.min(10, half - x - 6.25), Edges.between(part.face("side"), part.face("top")))
```

With this, Medium, Small, Medium, Small and Medium give 9093.94 and 5696.12 every time, in both programs. The
center coupler does it in this way.

Did you see a wrong shape after switching? Then build the model file again. A new design is right.

## Not chosen

CBF could calculate every arc itself, with formulas. The sketch is then right too, but you no longer see a radius on the corner in
the CAD program, and DESIGN-SKETCH-03 says that the program makes the round corners. That is too much for a sketch that no
model needs.
