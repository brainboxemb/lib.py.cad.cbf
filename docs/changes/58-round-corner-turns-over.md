# A round corner can turn over after switching sizes to and fro

**Kind:** SolidCraft finds a wrong solution, and CBF does not prevent it. The shape is wrong without a message.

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

## Where it is, and why

`_outline` in `src/cbf/backends/solidcraft/sketches.py` lets SolidCraft make the round corners with
`sketch.fillet`. After that, SolidCraft calculates where each arc goes: it must touch both lines, and have
this radius. More than one arc does that. When the sizes change a lot at once, SolidCraft can end at another one.

This is what the measurements point to; I cannot look inside SolidCraft. It is not the mistake of #57: the order
of the commands that repairs that one makes no difference here.

## What CBPF does

The same, and it goes wrong in the same way: 9093.94, 5696.12 and then 6376.52. So this is no step back. A model
in CBPF that does not have such a sketch does not show it.

## Which test missed it

The scenarios for parameters and configurations change a size once, in a new design. None of them goes back.

## Solution

In a sketch with parameters, CBF calculates the arc between two straight lines itself: where it begins, where it
ends, and a point halfway. SolidCraft then has nothing to choose. I wrote this sketch out in that way in a model
file, and then all sizes are right, also to and fro.

- The arcs of such a sketch get formulas instead of a radius. In the CAD program you do not see the radius as one
  dimension on the corner any more.
- It also takes away the cause of #57 for corners between two straight lines.
- DESIGN-SKETCH-03 says that CBF does not calculate round corners itself. This changes that choice, for these sketches.
- A corner next to an arc still needs `sketch.fillet`.
- Lines that are slanted by a parameter need a longer formula, with a square root. That must be measured first.
- MitCAD does not change, and neither do models without parameters.

## Ready when

- This example is a scenario that goes Small, Medium, Small, Medium in both programs, with the volumes above.
- The step that chooses a configuration goes to and fro in every scenario that uses it, and not only once.
- A sketch with slanted lines that follow a parameter is measured too.
