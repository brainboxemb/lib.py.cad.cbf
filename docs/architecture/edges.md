---
id: ARCH-EDGE-01
title: An edge is chosen by the faces of the shapes that made it
status: accepted
proven_by:
  - PROBE-EDGE-01
  - PROBE-EDGE-02
  - PROBE-EDGE-03
  - PROBE-EDGE-04
  - PROBE-EDGE-05
  - PROBE-FILLET-01
  - PROBE-FILLET-02
  - PROBE-SHELL-01
  - PROBE-SHELL-02
  - PROBE-SKETCH-01
  - PROBE-SKETCH-02
  - EDGE-01
  - EDGE-04
  - EDGE-05
  - EDGE-06
  - EDGE-07
  - FACE-01
  - THIS-01
  - PROBE-SMOOTH-01
  - PROBE-SMOOTH-02
---

# An edge is chosen by the faces of the shapes that made it

**Problem.** A fillet or a chamfer needs an edge that stays the same edge when the
model changes. An index or a point does not survive a change.

**Choice.** A basic shape has named faces, such as `plate.top` and `hole.side`. An edge
is where two faces meet. The author points at the shapes that are already in the model,
so no extra names are needed.

```python
plate = Box(60, 40, 10)
hole = Cylinder(d=12, h=20)
part = plate - hole

part.fillet(1, Edges.between(plate.top, hole.side))  # the rim of the hole
part.fillet(5, Edges.along(Axis.Z, of=plate))  # the four upright edges of the plate
part.chamfer(1, Edges.around(plate.top))  # every edge of the top, also the rim
```

| Shape | Faces |
| --- | --- |
| `Box`, `TaperedBox` | `top`, `bottom`, `left`, `right`, `front`, `back`, and `side` for those last four together |
| `Cylinder`, `Cone` | `top`, `bottom`, `side` |
| `Sphere`, `Torus` | `side` |
| an extrude | `top`, `bottom`, `side`, and `face("rim")` for a segment with that name |
| a loft | the same: `bottom` is on the first sketch, `top` on the other one |
| a rail of a `Dovetail` | `left`, `right`, `top`, `side` |
| a groove of a `Dovetail` | `left`, `right`, `bottom`, `side` |
| a revolve | `side`, and `face("rim")` for a segment with that name |

A face belongs to its shape and turns with it. `top` stays the top of the shape when the
shape lies on its side.

## The shape that you work on

You already named that shape before the dot, so its name is not needed again. `Edges.along` is
about that shape, and `this` gives its faces:

```python
board = board.chamfer(30, Edges.along(Axis.Z))
board = board.chamfer(1, Edges.around(this.top))
board = board.hole(this.top, d=5)
```

`this` is always the shape before the dot, as it is at that moment. It works where a method of a
solid takes a face, also in `mirror(this.left)` and with `this.face("rim")`. `board.top` stays a
face like any other, and another shape is always named.

A combined solid has no faces of its own, so `this.top` is refused there. So is `Sketch(this.top)`,
because it has no shape before the dot.

A combined solid has more than one shape, so there the author names one with `of`, as above. CBF
refuses the choice without it. Otherwise a pocket that is added later would join in unnoticed.

`Edges.between` and `Edges.around` get faces, because the two faces of an edge are often of two
shapes. There are no names such as `VERTICAL`: the axis says the same, and
the API stays small.

## A face of a free outline

CBF cannot know what the lines of an outline mean, so it has no names for the faces that they
make. The author gives a segment a name when its face is needed later:

```python
with Sketch(Plane.XZ) as half:
    Outline(0, 0).right(5, name="end").up(20, name="shaft").left(5).close()

pin = half.revolve(Axis.Y)
pin.chamfer(1, Edges.between(this.face("end"), this.face("shaft")))
```

- A segment of the sketch becomes a face of the solid. The corner between two segments becomes
  the edge between their two faces. So `Edges.between` can find every edge, and corners need no
  names of their own.
- A number for a segment would change when the author adds one before it. A name does not.
- An unknown name is refused, and so is a name that two segments have.

## Ask the shape as it is at that moment

A fillet makes new faces: the round corners. `body.side` is the four flat sides of the
box. `case.side` is those sides with the round corners between them.

```python
body = Box(60, 40, 20)
case = body.fillet(5, Edges.along(Axis.Z))

case.fillet(1, Edges.between(this.side, this.top))  # the whole outer rim
```

The same holds for a place. After `part = plate - hole`, the face is `hole.side` as long as `hole`
stays there. After `hole.move(x=15)` it is the side of a hole that is not in `part`.

## Smooth chains

Only the chosen edges change. `tangent_chain=True` also takes the edges that run on
smoothly from them. With `body.side` above, the four arcs of the rim are not chosen:

| | SolidCraft | MitCAD |
| --- | --- | --- |
| the chosen edges are the whole chain | the same result | the same result |
| the chain goes on, `tangent_chain=True` | goes on | goes on |
| the chain goes on, without it | only the chosen edges | refused by CBF, because MitCAD always goes on |

MitCAD can list its smooth chains, so CBF knows this before the fillet is made.

## Smooth edges

Two faces can run on into each other, as beside a round corner. There is an edge, but nothing
to round or cut off. A wide choice, such as every upright edge, easily has some of those. CBF
leaves them alone, and refuses the choice only when all its edges are smooth.

CBF does not calculate this. SolidCraft can select the edges where faces meet at an angle, and
MitCAD can tell how every edge runs. Both count less than 1 degree as smooth.

## Combined solids

A combined solid has no faces of its own: `(a - b).top` is refused, because it could mean
several faces. Ask the shapes in it. When a choice is not certain, CBF gives an error with
the line in the model file, and does not guess.

| Case | What the rule does | Rule |
| --- | --- | --- |
| join and cut, also inside each other | a face keeps its shape, however deep it is | EDGE-01 |
| a face that a cut splits | the edges of all its pieces | EDGE-02 |
| the same tool twice | each place has its own name; the unmoved shape is not one of them | EDGE-04 |
| the holes of a pattern | `holes.side` is the side of every copy, see [patterns](patterns.md) | PATTERN-03 |
| a part with a hole, used twice | refused: the hole is at two places. Finish the part before you copy it | EDGE-04 |
| flush faces that became one | the edges of the whole new face, from both shapes | EDGE-05 |
| a face that is gone, with a flush face beside it | refused | EDGE-05 |
| two cylinders in line that became one round face | the edges of the whole new face, from both shapes | EDGE-05 |
| a fillet over an earlier fillet | works on the faces that are left | EDGE-04 |
| the edge between a fillet and its own face | refused, because it is already smooth | EDGE-07 |

## The backend keeps the link with the names of the program

**Key point.** Our reference to a face is a shape and a side: `top` of this box. A CAD
program has its own name for that face. Only the backend of that program knows both. It
remembers which feature made which shape, and turns every name that it gets back into our
reference. The rest of CBF never sees a name of a program.

| Part | Knows |
| --- | --- |
| frontend, IR and `backends/plan/` | a shape and one of its sides |
| `backends/edges.py` | which faces were chosen and which lie beside an edge, both as our references |
| `backends/<program>/builder.py` | the link: which feature of the program made which shape |
| `backends/<program>/names.py` | how that program writes the names of faces and edges |

`tests/structure/test_layers.py` checks that the shared code has no name, command or
notation of a CAD program.

A fillet goes like this. The command holds the chosen faces as our references. Just before
it runs, the backend asks the program for the edges of the body and turns the names beside
them into our references. `backends/edges.py` compares the two and gives back the edges to
change. So no name of a program is predicted or stored in a model.

**When an operation changes the names.** The link is with the feature that made the shape,
not with the full name of a face. A program keeps that feature in the name, so the link
does not change with every operation:

| Case | What the program does | What the link gives |
| --- | --- | --- |
| a cut splits a face | gives each piece a number behind the same name | the same reference for every piece |
| faces become one | MitCAD keeps all names. SolidCraft keeps one name, but tells which face is at a point | the references of all faces that became one |
| a fillet or a chamfer | makes a face named after the edge that was there | a made face, with the references of the two faces that it lies between |
| a face is cut away | does not name it any more | nothing, so choosing it is refused |
| CBF joins loose pieces | makes an extra feature | the feature made no shape, so it is not in the link; the shapes keep theirs |
| a segment of an outline | names the face after the curve in the sketch | the name that the author gave to that segment. The builder remembers which curve that was |
| a new model | starts again with the first feature | the link is emptied |

**Only the program knows geometry.** CBF does not calculate whether two faces became one.
The backend of SolidCraft asks for a point on every face before it combines bodies, and
asks afterwards which face is at that point (`backends/solidcraft/merged.py`). When that
point was cut away, the choice can be refused although a part of the face is left.

**Difference that stays.** A tool that only touches a solid from outside cuts nothing.
SolidCraft counts the face it touches as the face of the tool, and MitCAD does not.

A name that the backend cannot read becomes a made face without neighbours. It is never
taken for a chosen face.

## Hollow shapes

After `shell`, `this.top` is the strip around the opening, and `this.inside.side` is the side of the
hollow. See [shell](shell.md).

A `draft` keeps the names of the faces, but CBF no longer knows where a tilted face is. See
[tapering](tapering.md).

## Later

**Not possible yet.** The edges of one fillet or chamfer itself, and all edges of a solid at
once ([#78](https://github.com/brainboxemb/lib.py.cad.cbf/issues/78)).

## What other libraries do

| Library | Choice | After a change of the model |
| --- | --- | --- |
| CadQuery | text about the result, `edges("\|Z")` | a new upright edge joins the choice |
| build123d | filters on the result, `edges().filter_by(Axis.Z)`, or the edges of the last operation | the same, or depends on the order |
| PythonSCAD | a solid that touches the edges, `board.fillet(5, mask)` | depends on the place of that solid |
| BOSL2, for OpenSCAD | when the shape is made, `cuboid(size, chamfer=30, edges="Z")` | does not change, but only edges of that shape |
| CBPF | `Edges` with fifteen kinds, some with names as text or points | depends on the kind |
