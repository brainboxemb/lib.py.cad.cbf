---
id: ARCH-PATTERN-01
title: A pattern is a shape and a layout, and the CAD program makes the copies
status: accepted
proven_by:
  - PROBE-PATTERN-01
  - PROBE-PATTERN-02
  - PROBE-PATTERN-03
  - PROBE-PATTERN-04
  - PATTERN-01
  - PATTERN-02
  - PATTERN-03
  - PATTERN-04
  - PATTERN-05
  - PATTERN-06
  - LINEAR-01
  - LINEAR-03
  - RECTANGULAR-01
  - CIRCULAR-01
  - SKETCH-05
---

# A pattern is a shape and a layout, and the CAD program makes the copies

**Problem.** Many models repeat a shape. With a loop the author calculates every place, and
has to collect the edges of every hole. In the CAD program the copies then have nothing to do
with each other.

**Choice.** `pattern` repeats a shape, and a layout says where the copies are:

```python
hole = Cylinder(d=8, h=20)
holes = hole.pattern(Rectangular(3, 2, x=30, y=40, centered=True))

part = (plate - holes).chamfer(1, Edges.between(plate.top, holes.side))
```

| Layout | Where the copies are |
| --- | --- |
| `Linear(4, x=20)` | in a row; with more than one of `x`, `y` and `z` it is slanted |
| `Rectangular(3, 2, x=30, y=40)` | in rows and columns |
| `Circular(6)` | around an axis, and they turn along |

- A layout is a value that knows nothing about the shape. So two shapes can use the same one.
- The count includes the shape itself. `centered=True` puts the middle of the layout where the
  shape was; without it the first copy is there.
- The result is one solid, just as after `a + b`. It keeps the origin and the faces of the
  shape.
- A pattern of a pattern repeats all copies: `hole.pattern(Linear(3, x=15)).pattern(Circular(6))`
  is a row that goes around.

**Places left out.** `skip` belongs to the layout, so two shapes can leave out the same places.
The other copies stay where they are.

```python
grid = Rectangular(
    9, 7, x=76, y=76, centered=True, skip=[(4, 3)]
)  # the fifth column, fourth row
row = Linear(6, x=20, skip=[0, 3])
```

- A place is the number that `range` gives, so the first one is 0. In a grid it is the number
  along each direction.
- A place that does not exist is an error, and so is one that is there twice. A typing mistake
  would otherwise give a hole that nobody asked for.

**As many as fit.** `Linear(y=50, within=230)` calculates its own count: the last copy is at most
230 mm from the first. That length is between the middles, because a layout does not know how big
the shape is. The author subtracts the edge.

**A pattern repeats a shape, not an operation.** The copies exist first, and then they are cut
or joined in one go. So [everything is still cut at once](cutting.md), and CBF does not have to
know the history of a solid.

## The faces of a pattern

`holes.side` is the side of every copy. So one choice takes the rims of all holes. When some
copies do not have the edge, CBF goes on with the others; when no copy has it, that is an error.

| You write | What it is |
| --- | --- |
| `holes.side` | the side of every copy |
| `hole.side` | refused when only the pattern is in the solid: which hole is meant is a guess |
| `(screw + sink).pattern(grid)`, then `sink.pattern(grid).side` | the side of every sink |
| `Sketch(holes.top)` | refused, because that face is at more than one place |

## From tree to commands

| Layer | What it does with a pattern |
| --- | --- |
| IR | one node with the shape and the layout. The copies are not written out |
| plan | calculates the layout in the world, and keeps the pattern as one part |
| backend, for a solid | makes the first body, repeats it with the pattern command of the program, and uses all bodies in one cut or join |

So the design in SolidCraft or MitCAD has a real pattern that you can edit there.

**On a sketch** the programs have a pattern command too, and CBF uses it. The backend draws the
first shapes, and then lets the program repeat their curves. The layout must stay in the plane: no
step along z, and only around Z.

The programs give the copied curves new ids, always in the order in which the first ones were
drawn. So the builder knows which copy belongs to a segment with a name, and
`panel.face("rim")` is that wall on every copy.

In three cases the plan writes out the copies, and the backend draws each of them:

| Case | Why |
| --- | --- |
| the first pattern of a pattern of a pattern | MitCAD does not repeat copies on a sketch. The last pattern is still a real one |
| a shape with something cut out, such as a ring | its parts are in [different sketches](sketches.md), and copies that lie over each other would then give another area |
| more than 500 copies | SolidCraft does not repeat more |

**Names of copied faces.** Both programs put the name of the first face in the name of a copy.
The backend remembers which layout a feature has, and turns that name back into our own
reference: the same side of the same shape, at the place of the copy. That is an addition to
[the link that the backend keeps](edges.md#the-backend-keeps-the-link-with-the-names-of-the-program).

| | SolidCraft | MitCAD |
| --- | --- | --- |
| a copied face | `F2:side@F3.1` | `F3:inst1(F2:side0)` |
| a copy of a copy | `F1:side@F2.5@F3.1` | `F3:inst1(F2:inst5(F1:side0))` |
| which direction of a grid counts first | the second | the first |

The order in a grid is different, so that number never leaves the backend.

**Places left out** go to the pattern command of the program, for a solid. On a sketch those
commands cannot leave out a place, so CBF repeats all shapes first and then takes the copies
away. The pattern stays one that you can edit:

| | How a copy goes away on a sketch |
| --- | --- |
| SolidCraft | it becomes a construction line, because deleting it takes the pattern apart |
| MitCAD | it is removed, and the pattern remembers that place |

Both programs keep the
first body, because that is the one they copy. So the plan lets the pattern begin somewhere else:

| What is left out | What the program gets |
| --- | --- |
| a place in the middle | the same pattern, without that number |
| the first place | a pattern that begins in another corner, and goes back from there |
| a whole row at the outside | a smaller pattern |
| all corners of a grid | a pattern along the second direction for every place along the first, joined |

| | SolidCraft | MitCAD |
| --- | --- | --- |
| the number of the first copy | 2 | 1 |
| a body that is left out | uses a name that we give | keeps its number |

**A count of 1** gives only the shape, because a model may calculate its count. The plan leaves
the pattern out then.

## What others do

build123d has layouts as values too (`GridLocations`, `PolarLocations`). CadQuery puts points on
its stack (`rarray`, `polarArray`) and the next step uses them. CBPF has a method for every kind,
such as `linear_pattern`, which repeats something that was done before.
