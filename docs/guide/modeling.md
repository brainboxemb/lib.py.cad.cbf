# Modeling guide

A *solid* is a 3D shape. Everything on this page makes a solid, or draws one.

Sizes are in millimeters, unless you [choose another unit](#in-inches). Angles are in
degrees. You can use a shape as often as you like, as `hole` below.

```python
from cbf import Box, Cylinder

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=20)

model = plate - hole - hole.copy().move(x=15)
```

A model file holds only the model; the examples also have a small header for the
overview. Give the final shape the name `model`. This file
is [examples/solid/operations/plate.py](../../examples/solid/operations/plate.py).

What is not possible yet is in [what CBF cannot do](limits.md).

This is the short version. Units, limits and examples of every function are in
[the API](../../api/README.md).

| You write | You get |
| --- | --- |
| `Box(length, width, height)` | a box with its center at the origin |
| `Cylinder(d=8, h=20)` or `Cylinder(r=4, h=20)` | a cylinder along Z with its center at the origin |
| `Cylinder(d=8, h=20, axis=Axis.X)` | the same cylinder along X |
| `TaperedBox(60, 40, 20, top_length=40, top_width=20)` | a box that is 40 x 20 at the top, with its center at the origin |
| `Sphere(d=20)` or `Sphere(r=10)` | a sphere with its center at the origin |
| `Cone(d=40, h=30)` | a cone with a point, with the middle of its height at the origin |
| `Cone(d=40, top_d=20, h=30)` | the same cone without its point |
| `Torus(major=30, minor=5)` | a ring around Z, as thick as 2 x 5 mm |
| `Box(60, 40, 10, anchor=Anchor.BOTTOM)` | a box that stands on the origin; works for every basic shape |
| `a - b` | `a` without the material of `b` |
| `a + b` | the material of both; they do not have to touch |
| `a & b` | only the material that both have |
| `a.copy()` | a second shape, equal to `a` |
| `a + Hole(this.top, d=5)` | `a` with a hole; also for `Fillet` and `Chamfer`. See [steps](#name-a-step-and-repeat-it) |
| `a.mirror(Plane.YZ)` | the mirror image of `a`; `a` stays. Also about a flat face, such as `this.left` |
| `a.mirror(boss, Plane.YZ)` | `a` with its step `boss` on both sides |
| `a.pattern(Linear(3, x=20))` | one solid with `a` and its copies; see [below](#repeat-a-shape) |
| `a.at(x=15)` | `a` itself, now with its origin at (15, 0, 0) |
| `a.move(x=5, z=2)` | `a` itself, now 5 mm further along X and 2 mm along Z |
| `a.rotate(x=90)` | `a` itself, now turned around its own origin: around X, then Y, then Z |
| `a.fillet(2, edges)` | `a` with the chosen edges round |
| `a.chamfer(1, edges)` | `a` with the chosen edges cut off |
| `a.scale(1.02)` | `a` made 2% larger, from its own origin |
| `a.scale(x=2, z=0.5)` | `a` made longer along X and flatter along Z |
| `a.split(Plane.YZ).positive` | the part of `a` on the +X side; `.negative` is the other side. See [below](#split-a-solid) |

Every basic shape has its middle at the origin, unless you give an `anchor`. See
[where a shape starts](../architecture/origin.md), also for other libraries.

## Place a shape, or make a second one

`at` puts a shape at a position. `move` moves it by a distance, from where it is. For a second
shape you write `copy()`. This holds for solids and for the shapes on a sketch.

```python
hole = Cylinder(d=8, h=20).at(x=-15)  # this is where hole is

hole.move(x=5)  # and now it is at -10

plate - hole - hole.copy().move(x=30)  # a second hole, 30 mm further
plate - hole - hole.copy().at(x=20)  # the same second hole, at 20
```

- `at`, `move` and `rotate` change the shape itself. After `hole.at(x=5)` on a line of its own,
  `hole` is at 5. What you made with it before does not change.
- In a loop, `move` goes on from the last place. Use `at` for a fixed position, or `copy()` first.
- `mirror`, `copy`, `fillet`, `chamfer`, `+`, `-` and `&` leave the shape as it is and give
  another one. So use the result.
- Do not write `hole + hole.move(x=30)`. That is twice the same hole, and you get an error. Write
  `hole + hole.copy().move(x=30)`.

See [placing and copying](../architecture/copying.md) for the reasons.

## Mirror a shape

`mirror` gives the image of a shape as a second one. Join it with the first when you want both.

```python
from cbf import Box, Cylinder, Plane

half = Box(30, 20, 5).at(x=15) - Cylinder(d=6, h=9).at(x=20)

model = half + half.mirror(Plane.YZ)
```

- On a sketch you mirror about an axis: `Circle(d=8).at(x=15).mirror(Axis.Y)` draws two circles.
- A face keeps its name, so `half.mirror(Plane.YZ).right` faces left.

Is only a part of it the same on both sides? Name the steps, and then the plane. You get the whole solid:

```python
from cbf import Anchor, Axis, Box, Cylinder, Plane

plate = Box(62, 46, 6, anchor=Anchor.TOP)
ear = Box(8, 30, 31, anchor=Anchor.BOTTOM).at(x=20)
bore = Cylinder(d=8, h=40, axis=Axis.X, anchor=Anchor.LEFT).at(x=10, z=18)

body = plate + ear
body = body - bore
model = body.mirror([ear, bore], Plane.YZ)
```

See [mirror](../architecture/mirror.md) for the reasons, and
[clevis.py](../../examples/solid/placement/clevis.py) for a complete part.

## Drill a hole

`hole` drills in a flat face. It gives another solid, so use the result. `this` is the shape before
the dot, so `this.top` is the top of the shape that you drill in.

```python
from cbf import Box, Counterbore, Countersink, this

plate = Box(60, 40, 10)
screws = plate.hole(this.top, d=5, at=[(-20, 0), (20, 0)], head=Countersink(10))

model = screws.hole(this.top, d=6.6, head=Counterbore(11, depth=6.5))
```

| You write | You get |
| --- | --- |
| `plate.hole(this.top, d=5)` | a hole through everything, at the origin of the face |
| `at=(10, 5)` | its center on the face, as in a sketch on that face |
| `at=[(-20, 0), (20, 0)]` | two equal holes |
| `plate.hole(this.top, Thread("M6"), depth=8)` | a tapped hole for M6; the program chooses the bore |
| `Thread("M6", modeled=True)` | the same, with the groove of the thread drawn, for example for a 3D print |
| `depth=6` | 6 mm deep from the face, with a flat bottom |
| `depth=6, bottom=DrillPoint()` | the same, with the point of a normal drill (118 degrees) below it |
| `bottom=DrillPoint(135)` | a point with another angle |
| `head=Countersink(10)` | a cone of 10 wide at the face, for a screw with a flat head |
| `head=Counterbore(11, depth=6.5)` | a wide part of 6.5 deep, for the head of a bolt |

- The center must lie on what is left of the face. The hole may go over the edge.
- Do you want to cut off the rim, or repeat the hole? Then [define it first](#name-a-step-and-repeat-it).
- Do you want to drill at an angle? Then cut with a `Cylinder`.

See [holes](../architecture/holes.md) for the reasons, and
[motor_plate.py](../../examples/solid/operations/motor_plate.py) and
[tapped_block.py](../../examples/solid/operations/tapped_block.py) for complete parts.

## Make it hollow

`shell` leaves walls of one thickness, inside the old faces. `open` is the face that is taken away.

```python
from cbf import Axis, Box, Edges, this

case = Box(90, 60, 30).fillet(5, Edges.along(Axis.Z))
case = case.shell(2, open=this.top)

model = case.fillet(1, Edges.around(this.inside.bottom))
```

| You write | You get |
| --- | --- |
| `case.shell(2, open=this.top)` | walls of 2 mm, without a top |
| `open=[this.top, this.front]` | two faces open |
| `case.shell(2)` | closed all around, and hollow |
| `Edges.between(this.side, this.top)` | the outer rim |
| `Edges.between(this.inside.side, this.top)` | the inner rim |
| `case.hole(this.inside.bottom, d=3)` | a hole through the floor, from inside |
| `Sketch(case.inside.bottom)` | a drawing on the floor, for example for posts |

- Round the outer corners before `shell`; the corners inside then fit.
- Drill after `shell`, because a hole that is there already gets a wall around it.

See [shell](../architecture/shell.md) for the reasons, and
[small_case.py](../../examples/solid/operations/small_case.py) for a complete part.

## Let it get narrower

`draft` tilts faces by an angle. `fixed` is the flat face that keeps its size.

```python
from cbf import Axis, Box, Edges, this

case = Box(60, 40, 20).fillet(5, Edges.along(Axis.Z))
case = case.draft(3, this.side, fixed=this.bottom)

model = case.fillet(1, Edges.around(this.top))
```

| You write | You get |
| --- | --- |
| `case.draft(3, this.side, fixed=this.bottom)` | walls that lean in by 3 degrees; the bottom keeps its size |
| `case.draft(-3, this.side, fixed=this.bottom)` | walls that lean out |
| `case.draft(3, [this.left, this.right], fixed=this.bottom)` | only two walls; not with round corners beside them |
| `(plate - hole).draft(3, hole.side, fixed=plate.top)` | a hole that gets wider below the top |
| `TaperedBox(60, 40, 20, top_length=40, top_width=20)` | the same idea, when you know the size of the top |
| `foot.loft(tip)` | from one drawing to another; see [below](#from-one-sketch-to-another) |

- Round the upright corners before `draft`, and the rim after it.
- You cannot draw or drill on a face that tilted.

See [tapering](../architecture/tapering.md) for the reasons, and
[plinth.py](../../examples/solid/operations/plinth.py) for a complete part.

## A rail and a groove that fit

`Dovetail` describes a slide once. From it you make the rail and the groove, so the two always fit.

```python
from cbf import Anchor, Box, Dovetail

slide = Dovetail(width=12, height=2, clearance=0.2, lip=0.8, radius=0.2)
coupler = Box(20, 30, 3, anchor=Anchor.TOP) + slide.rail(16, lead=0.3)
clamp = Box(16, 16, 6, anchor=Anchor.TOP) - slide.groove(16)

model = coupler + clamp.at(y=30)
```

| You write | You get |
| --- | --- |
| `Dovetail(12, 2, clearance=0.2)` | a rail of 12 wide at its top and 2 high, and a groove with 0.2 of room at every wall |
| `angle=60` | steeper sides; without it they are 45 degrees |
| `lip=0.8`, `neck=0.5` | an upright edge at the wide side, or an upright part at the foot |
| `radius=0.2` or `chamfer=0.2` | every corner round, or cut off |
| `taper=3` | each side narrows by 3 degrees to the right, so that the slide wedges |
| `slide.rail(16, lead=0.3)` | a rail of 16 long, of which the right end is smaller so that it finds the groove |
| `slide.groove(16, lead=0.3)` | a groove of which the left end, where the rail comes in, is larger |
| `slide.groove(16, entry=17)` | a groove with a pocket of 17 before it, to put the rail in from above |

- Both run along X with their origin on the face, halfway their length. The rail stands on it, and the groove
  goes down from it.
- On an upright face you rotate it: `slide.rail(16).rotate(x=-90, y=90)` stands out along Y.
- Keep `slide` in a file of its own when the two parts are in two files, and import it in both.
- The clearance is the room of the design. For what your printer does, both take a
  [compensation](#correct-a-size-for-the-printer): `slide.rail(16, compensation=PRINT)`.
- How much clearance fits depends on the parts. Print a short piece first, see [parts that fit](parts-that-fit.md).

See [dovetail](../architecture/dovetail.md) for the reasons, and
[clamp_slides.py](../../examples/component/clamp_slides.py) for a clamp that slides over a coupler, and one that
slides into it.

## Split a solid

`split` splits a solid with a plane. You choose a side by its place.

```python
from cbf import Axis, Box, Cylinder, Plane

clamp = Box(40, 50, 30) - Cylinder(d=20, h=60, axis=Axis.X)
halves = clamp.split(Plane.XY)

model = halves.positive.move(z=20) + halves.negative
```

- `positive` is the side that the plane faces: +Z for `Plane.XY`, -Y for `Plane.XZ` and +X for `Plane.YZ`.
- `Plane.YZ.offset(5)` splits 5 mm further. A flat face of another shape works as well, also under an
  angle.
- A cut can leave loose pieces. With a plane between them you choose one.
- A plane that does not go through the solid is refused.

See [splitting](../architecture/splitting.md) and [scaling](../architecture/scaling.md) for the reasons.
[clamp_halves.py](../../examples/solid/operations/clamp_halves.py) and
[drawer_knob.py](../../examples/solid/operations/drawer_knob.py) are complete parts.

## Repeat a shape

`pattern` repeats a solid or a 2D shape, and a layout says where the copies are.

```python
from cbf import Box, Cylinder, Edges, Rectangular

plate = Box(100, 60, 10)
hole = Cylinder(d=8, h=20)
holes = hole.pattern(Rectangular(3, 2, x=30, y=40, centered=True))

model = (plate - holes).chamfer(1, Edges.between(plate.top, holes.side))  # all six rims
```

| Layout | Where the copies are |
| --- | --- |
| `Linear(4, x=20)` | 4 in a row, each 20 mm further along x |
| `Linear(y=50, within=230)` | as many as fit, the last at most 230 mm from the first |
| `Rectangular(3, 2, x=30, y=40)` | 3 along x and 2 along y |
| `Circular(6)` | 6 around Z, evenly over a full turn; every copy turns along |
| `Circular(4, angle=90, axis=Axis.X, center=(0, 0, 20))` | 4 over 90 degrees, around another axis |

- The count includes the shape itself. The first copy is where the shape is. With
  `centered=True` the middle of the row or grid is there.
- A face such as `holes.side` means that face on every copy.
- You can repeat a pattern again: `hole.pattern(Linear(3, x=15)).pattern(Circular(6))`.
- `skip` leaves out places, counted from 0: `Linear(6, x=20, skip=[0, 3])`, or
  `Rectangular(3, 2, x=30, y=40, skip=[(2, 0)])` for the third along x in the first row.
- On a sketch `Rectangle(40, 3).pattern(Linear(5, y=6))` draws five bars. There a pattern can do
  less, because the CAD programs can: no step along z, no `skip`, no pattern of a pattern, no
  shape made with `-` or `&`, and at most 500 copies. Extrude the shape first when you need that.

See [patterns](../architecture/patterns.md) for the reasons,
[hole_row.py](../../examples/parameter/hole_row.py) for a row that grows with a parameter, and
[mft_top.py](../../examples/complete/mft_top.py) for a table top with slots in its grid of holes.

## Name a step, and repeat it

A step is a line in the timeline of the CAD program: a cut, a join, a hole, a fillet or a chamfer. `Hole`, `Fillet` and
`Chamfer` describe one before you use it, and `+` adds it. Then you can repeat or mirror it by its name:

```python
from cbf import Box, Chamfer, Countersink, Edges, Hole, Linear, this

plate = Box(100, 40, 10)
hole = Hole(this.top, d=5, at=(-40, 0), head=Countersink(10))
rim = Chamfer(1, Edges.between(this.bottom, hole.side))

finished = plate + hole + rim
model = finished.pattern([hole, rim], Linear(5, x=20))
```

- First what, then how: `finished.pattern([hole, rim], layout)` and `finished.mirror([hole, rim], Plane.YZ)`.
- `this` is the solid that gets the step. So you can use one `Hole` in several plates, but only once in each.
- `hole.side` is the wall of the hole, with its head.
- `plate.hole(...)`, `fillet` and `chamfer` do the same without a name.

A shape that you cut or join is its own name, and a step from a method has the solid after it:

```python
from cbf import Box, Cylinder, Edges, Linear

plate = Box(100, 20, 10)
hole = Cylinder(d=6, h=20).at(x=-40)
drilled = plate - hole
beveled = drilled.chamfer(1, Edges.between(plate.top, hole.side))

model = beveled.pattern([hole, beveled], Linear(4, x=25))
```

- The first step is a cut, a join or a hole.
- For one step you need no list: `drilled.pattern(hole, Linear(4, x=25))`. It is the same as
  `plate - hole.pattern(Linear(4, x=25))`.
- The solid already has the first one, so the layout begins there. It cannot have `centered=True`.

See [steps](../architecture/steps.md) for the reasons, and
[screw_plate.py](../../examples/solid/operations/screw_plate.py) for a complete part.

## Draw a sketch

A *sketch* is a drawing on a plane. Give it a height with `extrude`, or turn it around an axis
with `revolve`, and you have a solid.

```python
from cbf import Anchor, Box, Circle, Plane, Rectangle, Sketch

with Sketch(Plane.XZ) as front:
    Rectangle(60, 40) - Circle(d=20).at(x=30)

bracket = front.extrude(8)

case = Box(95, 66, 24, anchor=Anchor.BOTTOM)
with Sketch(case.front) as ports:
    Rectangle(10, 4).at(x=-31, y=9.5)
    Circle(d=7).at(x=12, y=11)

model = case - ports.extrude(-8)
```

| You write | You get |
| --- | --- |
| `Sketch(Plane.XZ)` | a drawing on a plane: `XY` faces up, `XZ` faces the front, `YZ` faces right |
| `Sketch(Plane.XZ.offset(3))` | the same, on a plane 3 mm further to the front |
| `Sketch(case.front)` | a drawing on a flat face; it starts straight above the origin of the shape |
| `Rectangle(length, width)`, `Circle(d=8)` | a 2D shape with its center at the origin of the sketch |
| `Rectangle(60, 40, radius=5)` | the same rectangle with round corners |
| `Slot(28, 8)` | a slot of 28 long over its round ends, and 8 wide |
| `Ellipse(60, 30)` | an ellipse of 60 along x and 30 along y |
| `RegularPolygon(6, across_flats=13)` | a hexagon that stands on a side, for a wrench or a nut of 13 |
| `Text("M6", height=5)` | letters, of which a capital is 5 high; see [below](#write-a-text) |
| `Outline(0, 0)...close()` | a free 2D shape; see [below](#draw-a-free-outline) |
| `a - b`, `a + b`, `a & b`, `move`, `mirror`, `at`, `rotate`, `copy`, `pattern` | the same as for a solid, on the sketch |
| `front.extrude(10)` | a solid of 10 mm, to the side that the plane faces |
| `front.extrude(-2)` | the other side; from a face that is into the material |
| `front.extrude(10, centered=True)` | 5 mm on each side of the sketch |
| `front.extrude(through_all=True)` | a cut through everything, without a size; use it as `plate - front.extrude(through_all=True)` |
| `front.revolve(Axis.Y)` | a full turn around the y of the sketch; on `Plane.XZ` that is the Z axis |

- What you make in the block is drawn. What you use in another shape is not drawn itself, so
  after `Rectangle(60, 40) - Circle(d=20)` there is no separate circle.
- Shapes may cross. A hole may lie partly outside the outline.
- `copy` draws a second shape: `hole.copy().move(x=15)`. `at` and `move` place the one you have.
- Place and turn a shape in the sketch when its place belongs to the drawing:
  `Slot(28, 8).at(20, 10).rotate(45)` on `Sketch(plate.top)`. Then the solid is at the right place at
  once, and you do not have to move or rotate it afterwards.
- An extrude has the faces `bottom` (on the sketch), `top` and `side`. Its upright edges are
  `Edges.along()`.
- `through_all=True` goes into the material from a face, and to both sides from a plane. You can only
  cut with it. See [cutting through everything](../architecture/through.md).
- A drawing that you revolve may touch the axis, but not cross it.

See [how a sketch works](../architecture/sketches.md), and [nut_plate.py](../../examples/sketch/nut_plate.py)
for a plate with round corners, slots and a hexagon.

### Write a text

A `Text` is a 2D shape like the others: draw it on a face, and raise or engrave it.

```python
from cbf import Align, Box, Sketch, Text

plate = Box(80, 30, 4)
with Sketch(plate.top) as name:
    Text("TILE", height=10).at(y=5)
with Sketch(plate.top) as number:
    Text("#1", height=6, align=Align.LEFT).at(x=-35, y=-8)

model = plate + name.extrude(1) - number.extrude(-1)
```

| You write | You get |
| --- | --- |
| `Text("M6", height=5)` | one line with its middle at the origin; a capital is 5 high |
| `Text("M6", height=5, align=Align.LEFT)` | the same line, which begins at the origin |
| `Text("M6", height=5, font="Arial", bold=True)` | letters of a font that is installed on your computer |

- Without `font` you get Liberation Sans. It does not have to be installed, and is the same in both
  programs.
- On a plane, as in `Sketch(Plane.XY)`, you get loose letters. They are one shape, so you can move
  them or combine them with something.
- A text is one line. Make a `Text` for every line.
- `mirror` works after the extrude, not on the sketch.

See [how a text works](../architecture/text.md) for its limits.

### Draw a free outline

An `Outline` starts at a point and goes on from there, one segment at a time.

```python
from cbf import Axis, Edges, Outline, Plane, Sketch, this

with Sketch(Plane.XZ) as half:
    (
        Outline(0, 0)
        .right(5, name="end")
        .up(20, name="shaft")
        .right(4)
        .up(6, radius=3)
        .left(9)
        .close()
    )

pin = half.revolve(Axis.Y)
model = pin.chamfer(1, Edges.between(this.face("end"), this.face("shaft")))
```

| You write | You get |
| --- | --- |
| `.right(5)`, `.left(5)`, `.up(5)`, `.down(5)` | a line in that direction |
| `.line_to(10, 5)` | a line to a point on the sketch |
| `.line_by(10, 5)` | a line to a point 10 to the right and 5 up from here |
| `.arc_to(10, 0, through=(5, 5))` | an arc to a point, through another point |
| `.close()` | the last line, back to the start |
| `radius=3` | the corner at the end of this segment becomes round |
| `name="shaft"` | a name for this segment; `pin.face("shaft")` is the face that it makes |

Only give a name to a segment whose face you need later. [star_knob.py](../../examples/complete/star_knob.py)
and [wall_hook.py](../../examples/complete/wall_hook.py) are two complete models.

### From one sketch to another

`loft` makes a solid from the drawing on one sketch to that on another one.

```python
from cbf import Plane, Rectangle, Sketch

with Sketch(Plane.XY) as foot:
    Rectangle(60, 40)
with Sketch(Plane.XY.offset(30)) as tip:
    Rectangle(30, 20)

model = foot.loft(tip)
```

- The planes are parallel, and each sketch has one shape. Cut away a second loft for a hole.
- The faces are `bottom` (on the first sketch), `top` (on the other one) and `side`.
- From one kind of shape to another, such as a square to a circle, the two CAD programs differ a
  little. Between two rectangles or two circles they are equal.

[duct.py](../../examples/sketch/duct.py) is a complete part.

## Choose edges

You choose an edge by the faces beside it. Every basic shape has named faces, such as
`plate.top` and `hole.side`.

```python
from cbf import Axis, Box, Cylinder, Edges

plate = Box(60, 40, 10)
hole = Cylinder(d=16, h=20)

rounded = plate.fillet(5, Edges.along(Axis.Z))  # the four upright edges
drilled = rounded - hole
smooth = drilled.fillet(2, Edges.between(plate.top, hole.side))  # the rim of the hole

model = smooth.chamfer(1, Edges.around(plate.bottom))  # every edge of the bottom
```

- `this` is the shape before the dot: `case.fillet(1, Edges.around(this.top))` rounds the edges of
  the top of `case`. A combined solid has no faces of its own, so name a shape there.
- `Edges.along` is about the shape that you work on. In a combined solid you name the shape:
  `drilled.fillet(5, Edges.along(Axis.Z, of=plate))`.
- Ask a face of the shape as it is at that moment. `plate.side` is the four flat sides;
  `rounded.side` has the round corners too.
- Only the chosen edges change. With `tangent_chain=True` a fillet goes on along edges that
  run on smoothly.
- When a choice is not certain, you get an error with the line in your model. See
  [how edges are chosen](../architecture/edges.md) for the difficult cases.

## Change sizes in the CAD program

A `Parameter` is a size with a name. In the CAD program you find it in the list of parameters, and when you
change it there, the design follows.

```python
from cbf import Box, Circle, Linear, Parameter, Sketch, Type, cadmath

length = Parameter(100)
wall = Parameter(4)
inner = Parameter(length - 2 * wall)
holes = Parameter(cadmath.floor((length - 20) / 25) + 1)

plate = Box(length, 20, wall)
with Sketch(plate.top) as drill:
    Circle(d=cadmath.min(5, length / 10)).pattern(Linear(holes, x=25, centered=True))

model = plate - drill.extrude(-wall) + Box(inner, 2, 10)
```

- Make it at the top of the file. The name of the variable is the name in the CAD program.
- Without a type it is a length. The others are `Parameter(5, Type.ANGLE)` in degrees, `Parameter(4, Type.COUNT)` for a
  number of things, and `Parameter(0.5, Type.RATIO)` for any other number without a unit. A calculation gets its
  type by itself.
- Calculate with `+`, `-`, `*` and `/`, and with [cadmath](../../api/parameter/cadmath): `min`, `max`, `abs`, `sqrt`,
  `floor`, `ceil`, `round`, `sin`, `cos`, `tan` and `atan`. They work with ordinary numbers too.
- `from cbf.helpers import half, midpoint` gives two short [helpers](../../api/helpers): `half(length)` is `length / 2`,
  and `midpoint(left, right)` is the place in the middle.
- `if length > 50:` is refused, because CBF knows only the length of this moment. `cadmath.value(length)` gives
  that number. What you make with it does not follow.
- The number of copies can follow for a solid that you cut away or join, and for shapes on a sketch (in MitCAD only when
  you cut with them). Repeat a chamfer or fillet [together with its hole](#repeat-a-shape): after such a pattern it is
  refused. An angle of `rotate` cannot follow. You get a clear error.
- In a file that another one imports, a `Parameter` is an ordinary number. Link the sizes that you want to
  change: `Knob(diameter=size)`.

### Give a part its own parameters

A size of [a component of your own class](#a-component-of-your-own-class) can be a parameter too:

```python
from cbf import Box, Parameter, component


@component
class Tray:
    size = Parameter(60)
    wall = Parameter(3)

    def build(self):
        inside = self.size - 2 * self.wall
        return Box(self.size, self.size, 20) - Box(inside, inside, 20).move(z=self.wall)


model = Tray()
```

- Open this file, and you find `size` and `wall` in the CAD program.
- A file above it makes its own parameters and links them: `Tray(size=size)`. A size that you do not link is an
  ordinary number there.
- Make calculations in `build()`. `Parameter(size / 2)` in a class is refused.

[tray.py](../../examples/parameter/tray.py) is such a part, and
[trays.py](../../examples/parameter/trays.py) the file above it, with two sizes.

See [parameters](../architecture/parameters.md) for the reasons, and
[rail_cover.py](../../examples/parameter/rail_cover.py) for a cover that gets more holes when it gets longer.

## Give a model several sizes

`Configurations` gives your model a list of sizes with a name. In the CAD program you choose one from that list.

```python
from cbf import Configuration, Configurations, Cylinder, Parameter

outside = Parameter(9)
bore = Parameter(4.5)

model = Configurations(
    Cylinder(d=outside, h=10) - Cylinder(d=bore, h=11),
    Configuration("M3", outside=7, bore=3.4),
    Configuration("M4"),
    Configuration("M5", outside=10, bore=5.5),
    active="M4",
)
```

- A parameter that you do not name keeps the value that it has in the file. So `M4` is the spacer as you wrote it.
- `active` is the one that a new design shows. Without it, that is the first one.
- A parameter that is a calculation follows in every configuration, unless you give it a number there.
- Every configuration must have the same steps. You get an error when `cadmath.value` makes a step different.
- A fillet keeps the edges of the active configuration. When another one has more holes, the edges of the extra
  holes stay sharp there.
- In a file that another one imports, only the model itself counts.

See [configurations](../architecture/configurations.md) for the reasons, and
[spacer.py](../../examples/parameter/spacer.py) for the whole example.

## Make a shape of your own

A class that extends `Solid` is a shape with your own sizes. `build()` returns the solid. After
that you use it like a box.

```python
from cbf import Box, Cylinder, Edges, Solid, this


class Knob(Solid):
    diameter = 40
    bore = 10

    def build(self):
        head = Cylinder(d=self.diameter, h=16)
        hole = Cylinder(d=self.bore, h=20)
        self.top = head.top
        self.wall = hole.side
        return head - hole


knob = Knob(bore=12).at(x=30)
knob = knob.chamfer(1, Edges.between(this.top, this.wall))

model = knob + Knob().at(x=-30) + Box(60, 10, 16)
```

- The sizes are at the top of the class. Give only the ones that differ: `Knob(bore=12)`.
- A face that you keep in `build()` has your own name outside: `knob.wall`, or `this.wall`. It follows
  the shape when you move, copy or repeat it.
- The origin of the shape is the origin in `build()`.
- Do you only need other sizes, and no faces? Then a function that returns a solid is enough.

See [own shapes](../architecture/own-shapes.md) for the reasons, and
[posts.py](../../examples/solid/shapes/posts.py) for a plate with two kinds of posts.

### Use it in another model file

Import the file by its name, as in any Python program:

```python
import knob

model = knob.Knob(bore=12)
```

- CBF looks for `knob.py` beside your file. For files in other places, write `proj.yml` beside your file.
  Its paths start at that file, CBF also looks in the folders in them, and the first that has the
  file wins:

  ```yaml
  import_paths:
    - ../../../catalog.cad.cbf/models
  ```

- A model that you import uses the `proj.yml` beside itself, so you do not repeat its folders.
- A program can also give the folder that has all your models:
  `Forge(SolidCraft(), model_path="models")`, or `--model-path models` on the command line.
- The `model` in the other file is not built.
- An error names the line in your file and the line in the other one.
- A program can list the files that a model uses, without running it: `Forge().list_files("lamp.py")`.

See [importing](../architecture/importing.md) for the details, and
[lamp_foot.py](../../examples/solid/shapes/lamp_foot.py) for a foot with a post from `posts.py`.

## Make a design of more parts

A *component* is a part with a name. In the CAD program you see it in the tree, and you can move it.
Make its solids in a `with` block:

```python
from cbf import Box, Component, Cylinder

with Component("Table") as table:
    with Component("Top"):
        Box(800, 400, 20).at(z=410)
    with Component("Leg") as leg:
        Cylinder(d=40, h=400).at(z=200)
    leg.at(x=-350)
    leg.copy().at(x=350)

model = table
```

- What you make in the block belongs to the component. A solid that you use in another one, as in
  `plate - hole`, does not count itself, just as on a sketch.
- A solid that is left over counts as well. After `plate - hole.copy().at(x=20)`, `hole` itself is
  still in the component. Make such a solid before the block, or use it too.
- `at`, `move`, `rotate` and `copy` do what they do for a solid. A copy is the same part at another
  place. When you change that part in the CAD program, all places change.
- Two components with the same name must be the same. A part that is different needs another name.
- `-`, `fillet` and the like work on a solid in the block, and not on a component.

See [components](../architecture/components.md) for the reasons, and
[table.py](../../examples/component/table.py) for a table with four legs.

### Color and material

```python
from cbf import Box, Component, Cylinder, Material, Materials

petg = Material("PETG", density=1.27)

with Component("Knob") as model:
    with Component("Head", color="#ff8800", material=petg):
        Box(20, 20, 10).at(z=15)
    with Component("Pin", material=Materials.STEEL):
        Cylinder(d=6, h=20)
```

- `Materials` has steel, aluminum, PLA and other common materials. See the
  [whole list](../../api/component/materials.yml).
- For another one, give a name and a density in g/cm³. It can have a color:
  `Material("PETG", density=1.27, color="#ff8800")`. The color of a component goes before it. With a material, `measure` also gives the mass in grams.
- You can set them later: `leg.color = "#3366ff"`, or `leg.material = Materials.STEEL`.
- All places of a component have its color and material. For another color you need another name.
- A component in it keeps its own color and material.

See [stool.py](../../examples/component/stool.py) for a wooden stool on steel legs.

### A component of your own class

Put `@component` above a class with sizes and `build()`, which returns one solid. Then every `Knob()` is a
component:

```python
from cbf import Component, Cylinder, component


@component
class Knob:
    bore = 10

    def build(self):
        return Cylinder(d=40, h=16) - Cylinder(d=self.bore, h=20)


with Component("Panel") as model:
    Knob().at(x=-50)
    Knob().at(x=50)
    Knob(bore=12).at(y=80)
```

- This gives two parts: `Knob`, which is there twice, and `Knob (bore=12)`.
- A size that you link to a parameter is not in the name, unless two different parts would get the same name.
- The name is that of the class. For another name, write `@component(name="Star knob")`.
- It can have a color and a material too: `@component(color="#ff8800")`.
- It can have a [compensation](#correct-a-size-for-the-printer) for the printer as well.
- Do you want to cut, join or round the shape itself afterwards? Then make a
  [shape of your own](#make-a-shape-of-your-own), with `(Solid)` and without `@component`.
- To use such a shape of another file as a component, write `Knob = component(star_knob.StarKnob)` in your own model. Other
  models can then still use `StarKnob` as a solid.

See [panel.py](../../examples/component/panel.py) for a panel with three knobs.

### Correct a size for the printer

A 3D printer often makes a pin too thick and a hole too small. `Compensation` says how much that is for one side, and
`shrink` and `grow` correct a size with it.

```python
from cbf import Compensation, Cylinder, component, shrink


@component
class Pin:
    diameter = 10

    def build(self):
        return Cylinder(d=shrink(self.diameter, self.compensation), h=20)


PRINT = Compensation(0.1)
PrintedPin = component(Pin, compensation=PRINT)

model = PrintedPin()  # 9.8 wide
```

| You write | You get |
| --- | --- |
| `Compensation(0.1)` | 0.1 mm for each side |
| `Compensation(relative=0.005, minimum=0.15, maximum=0.3)` | half a percent of the size for each side, at least 0.15 and at most 0.3 |
| `shrink(10, PRINT)` | 9.8, for a pin |
| `grow(10, PRINT)` | 10.2, for a hole |
| `grow(10, PRINT, sides=1)` | 10.1, for a depth, which has one side |
| `component(Pin, compensation=PRINT)` | the same part, in which `self.compensation` is `PRINT` |
| `slide.rail(16, compensation=PRINT)`, `slide.groove(16, compensation=PRINT)` | a rail with every wall 0.1 inward, or a groove with every wall 0.1 outward |

- Nothing changes by itself: only a size with `shrink` or `grow` around it.
- Without a compensation `self.compensation` changes nothing, so `Pin()` is 10 wide.
- A component in another one does not take over its compensation.
- **Do not let the slicer correct the same thing.** Then it counts double, and the parts get too loose.

See [parts that fit](parts-that-fit.md) for how much room to give, and
[pin_and_plate.py](../../examples/component/pin_and_plate.py) for a pin in a hole.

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

### In inches

A number in a model has no unit. The backend says what it means:

```python
forge = Forge(SolidCraft(units="in"))
```

On the command line that is `--units in`. The choices are `mm`, `cm`, `m`, `in` and `ft`. You
then also see and measure the design in that unit. The model file does not know its unit, so
write it in a comment when it is not millimeters.

When a cut leaves loose pieces, you get a warning with the line in your model. The model
is still built:

```text
plate.py:9: SeparatePiecesWarning: This solid fell apart into 2 separate pieces.
```
