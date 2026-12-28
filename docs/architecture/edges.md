---
id: ARCH-EDGE-01
title: An edge is chosen by the faces of the shapes that made it
status: proposed
proven_by:
  - PROBE-EDGE-01
  - PROBE-EDGE-02
  - PROBE-EDGE-03
  - PROBE-FILLET-01
  - PROBE-FILLET-02
  - PROBE-SHELL-01
  - PROBE-SHELL-02
---

# An edge is chosen by the faces of the shapes that made it

This page is a proposal. No code uses it yet.

**Problem.** A fillet or a chamfer needs an edge that stays the same edge when the
model changes. An index or a point does not survive a change.

**Direction.** A basic shape has named faces, such as `plate.top` and `hole.side`. An
edge is where two faces meet. The author points at the shapes that are already in the
model, so no extra names are needed.

```python
plate = Box(60, 40, 10)
hole = Cylinder(d=12, h=20)
part = plate - hole

part.fillet(1, Edges.between(plate.top, hole.side))  # the rim of the hole
part.fillet(5, Edges.along(plate, Axis.Z))  # the four upright edges of the plate
part.chamfer(1, Edges.around(plate.top))  # every edge of the top, also the rim
```

| Shape | Faces |
| --- | --- |
| `Box` | `top`, `bottom`, `left`, `right`, `front`, `back`, and `side` for those last four together |
| `Cylinder`, `Cone` | `top`, `bottom`, `side` |
| `Sphere`, `Torus` | `side` |

**Rules.**

- A face belongs to its shape and turns with it. `top` stays the top of the shape when
  the shape lies on its side.
- `along` takes the edges between two faces of the shape itself. A slot that is cut
  later adds upright edges, but not to this choice.
- A shape that is used twice means both places. `hole.move(x=15).side` means only the
  hole at that place.
- No edge found is an error, with the line in the model file.
- Only the chosen edges change. `tangent_chain=True` also takes the edges that run on
  smoothly from them.

**A shape that was finished.** A fillet makes new faces: the round corners. Ask a face of
the shape that you have at that moment. `body.side` is the four flat sides of the box.
`case.side` is those sides with the round corners between them.

```python
body = Box(60, 40, 20)
case = body.fillet(5, Edges.along(body, Axis.Z))

case.fillet(1, Edges.between(case.side, case.top))  # the whole outer rim
```

The same line has to work after hollowing the case, which comes later. The strip that is
left at the open top still counts as `top`, and the faces inside have names of their own.
So `side` and `top` give the outer rim only, and a name such as `RIM_TOP` is not needed.

**Smooth chains.** With only the flat sides, four arcs of the rim are left out.

| | SolidCraft | MitCAD |
| --- | --- | --- |
| the chosen edges are the whole chain | the same result | the same result |
| the chain goes on, `tangent_chain=True` | goes on | goes on |
| the chain goes on, without it | only the chosen edges | refused by CBF, because MitCAD always goes on |

MitCAD can list its smooth chains, so CBF knows this before the fillet is made.

**What other libraries do.**

| Library | Choice | After a change of the model |
| --- | --- | --- |
| CadQuery | text about the result, `edges("\|Z")` | a new upright edge joins the choice |
| build123d | filters on the result, `edges().filter_by(Axis.Z)`, or the edges of the last operation | the same, or depends on the order |
| CBPF | `Edges` with fifteen kinds, some with names as text or points | depends on the kind |

**How the backend finds the edge.** Both programs name an edge after the two faces that
meet: `F1:+z|F2:side` in SolidCraft and `E{F1:top|F2:side0}` in MitCAD. The number is the
command that made the shape, and the backend knows which shape that was. It looks the
names up while it builds. They are never stored in a model, because they point at
another shape when the order of the commands changes.

**Still open.**

- When two flush faces become one, SolidCraft keeps the name of one of them. The
  backend then has to find the face by its place.
- The edges of one fillet or chamfer itself cannot be chosen yet.
- The faces inside a hollow shape need a way to choose them, for example for a sketch on
  the floor. The Raspberry Pi case in the CBPF catalog is the test for that. It also needs
  sketches on a face, patterns, text and material.
