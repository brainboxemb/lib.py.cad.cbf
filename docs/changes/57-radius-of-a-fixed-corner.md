# A round corner gets a wrong shape when its radius changes

**Kind:** a mistake in CBF, in SolidCraft. The shape is wrong without a message, so this is the most serious one.

## Smallest example

```python
from cbf import Parameter, Plane, Rectangle, Sketch

r = Parameter(10)
with Sketch(Plane.XY) as drawing:
    Rectangle(80, 40, radius=r)

model = drawing.extrude(10)
```

Build it, and change `r` in the CAD program.

CBF does not have to notice that change, and it cannot. The point is what CBF sends when it builds the design: a sketch
that can only have the right shape with the first radius. A test does what an author does here: it builds the model, changes
the parameter in the program and measures the volume.

## Expected and measured

By hand, the volume is `(80*40 - (4 - pi)*r**2) * 10`.

| r | Expected | SolidCraft 0.77.0 | MitCAD 0.98.0 |
| --- | --- | --- | --- |
| 10, as built | 31141.59 | 31141.59 | 31141.59 |
| 5 | 31785.40 | **27115.83** | 31785.40 |
| 15 | 30068.58 | **31930.83** | 30068.58 |

With 15 the plate is also 90.6 mm long instead of 80. When you build the file again with the new number, it is
right. The mistake is there after a change of the parameter, and after a choice of another configuration.

It happens at a corner whose place follows nothing, when its radius does follow a parameter. With
`Rectangle(size, size / 2, radius=size / 8)` the corners follow too, and then it is right.

## Where it is, and why

Both are in `src/cbf/backends/solidcraft/sketches.py`:

- **`_rectangle` does not use the command that SolidCraft has for this**, `sketch.rectangle.rounded`. It draws four lines, and
  rounds each corner with `sketch.fillet`. That was the choice in DESIGN-SKETCH-12, because the command only works along
  the axes of the sketch, and four lines also work for a rectangle that is rotated.
- **`_hold` fixes the wrong points.** It came with parameters in #49. A point that follows nothing must stay in its place,
  so CBF fixes the end of every line, after `sketch.fillet`. But a fillet makes the line shorter: its end is then the
  point where the arc begins, and no longer the corner. That point has to move when the radius changes.

So the second mistake also hits a corner that an author rounds in an `Outline`, for which there is no such command.

## What CBPF does

For a rectangle with round corners it uses `sketch.rectangle.rounded` (`SketchRoundedRectangleCommand`). For a corner in a
path it fixes the points before it makes the round corners (`SketchFixPointsCommand`). The rectangle of the
example, drawn as a path, gives 31785.40 and 30068.58 there, in the same SolidCraft. So this worked before.

## Which test missed it

None of the scenarios of `features/parameter/parameter.feature` has a radius that follows a parameter.

## Solution

1. **A rectangle with round corners along the axes of its sketch becomes `sketch.rectangle.rounded` in SolidCraft**, also
   without parameters. In the design it is then one rectangle with one radius, as when you draw it yourself.
2. **For a corner in an `Outline`, and for a rectangle that is rotated, CBF fixes the points first** and rounds the corners after
   that.

I measured both by hand in SolidCraft 0.77.0, to and fro, and every volume was right:

| What I tried | Sizes |
| --- | --- |
| `sketch.rectangle.rounded`, only the radius follows | 10, 5, 15, 10, 19, 1, 10 |
| the same, the length and the radius follow | 80 and 10, 60 and 5, 160 and 15, and back |
| the same, everything follows one size | 80, 60, 160, 80, 40, 80 |
| fix first, then round: a corner outwards and one inwards | 10 and 5, 10 and 9, and back |

The same mistake was found in two more places while building: a corner beside a slanted line, and a loft between two such
sketches. A corner of which only one side follows also moved. SolidCraft holds a point only with a formula. So CBF writes the
fixed side of such a corner as a formula from the origin of the sketch.

What it changes for the rest:

- The commands of every model with such a rectangle change in SolidCraft, also without parameters. The shape stays the same.
- The names of the four walls must still be found, for a fillet or a sketch on one of them. The builder now
  gets the ids of the lines from the answer of SolidCraft.
- DESIGN-SKETCH-12 gets the new choice.
- **MitCAD keeps its four lines when there are parameters.** It has such a command too, `sketch.rectangle` with a radius. But when I
  let that radius follow a parameter, 5 gave 26035.40 instead of 31785.40.

## The same for other shapes

CBF draws two other shapes with loose lines and arcs as soon as something in the sketch follows a parameter
(`_WITH_CORNERS`), while the program has a command for it:

| Shape | Without parameters | With parameters | Can the own command follow a parameter? |
| --- | --- | --- | --- |
| `Rectangle` | lines in both | lines in both | not looked at: four lines are what you get then as well |
| `Rectangle(radius=...)` | lines and fillets in both | the same | SolidCraft yes, MitCAD no |
| `Slot` | own command in both | lines and arcs in both | SolidCraft yes, when its two centers are fixed. MitCAD no: the width must be a number |
| `RegularPolygon` | own command in both | lines in both | SolidCraft yes. MitCAD no: a corner must be a number |
| `Circle`, `Ellipse`, `Text` | own command in both | not made into lines | |

These two do not give a wrong shape, as far as I know. SolidCraft can use its own commands there too. That is better to read in the
design, but it is not needed for this mistake, so it is not part of this issue.

## Ready when

- A scenario changes the radius of a rectangle, of a corner outwards and of a corner inwards, larger and smaller and
  back again, and measures every volume in both programs.
- The same for a rectangle that is rotated.
- A check shows that SolidCraft gets `sketch.rectangle.rounded`, and that a fillet on one wall of it still works.
- All other scenarios with measurements still pass.
