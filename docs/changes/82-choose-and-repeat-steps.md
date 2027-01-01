# Choose, repeat and mirror every step

**Kind:** a new function, and a step that is now made in another way. Both programs. For #82 and #96.

**Agreed** on 2027-01-01, with `plate + hole + rim`. Cuts stay together when a size follows a parameter: also agreed.

#60 made a cut, a join, a fillet and a chamfer into steps that a pattern repeats. Three things were left:

- `mirror` still copies a body, and not the step.
- `plate - a - b - c` still makes loose bodies, and one combine for all of them.
- A `hole` is not a step that you can choose. You also name steps in two ways: a cut by its tool, and a chamfer only by
  the solid after it.

## What it is for

A mounting plate with a row of screw holes, each with its chamfer. And a clevis: one ear with its boss and its bore, and
the same on the other side. You make it once, and change it once.

## How you write it

### Choose a step

A step has the name of what you made it with, or of the solid after it. That is the rule of #60, now for a hole too:

```python
plate = Box(100, 40, 10)
drilled = plate.hole(this.top, d=5, at=(-40, 0))

model = drilled.pattern(drilled, Linear(5, x=20))
```

### Define a step first

`Hole`, `Chamfer` and `Fillet` take what the methods take. `+` adds them to a solid, in that order:

```python
hole = Hole(this.top, d=5, at=(-40, 0), head=Countersink(10))
rim = Chamfer(1, Edges.between(this.bottom, hole.side))

finished = plate + hole + rim
model = finished.pattern([hole, rim], Linear(5, x=20))
```

- `+` with a solid adds material. `+` with a `Hole`, a `Chamfer` or a `Fillet` adds that step.
- `plate - hole` is refused, with a message that says to use `+`. So is `hole + rim` without a solid before it.
- The methods stay. `plate.hole(...)` is the same as `plate + Hole(...)`.
- `this` is the solid that gets the step. So you can use one `Hole` in several plates.
- `hole.side` is the round wall of the hole, with its head. Until now a hole had no face that you could name.
- The same definition twice on one solid is refused, because its name would then mean two steps.

### Mirror steps

The same order as in `pattern`: first what, then how.

```python
body = plate + ear
body = body + boss
body = body - bore

model = body.mirror([ear, boss, bore], Plane.YZ)
```

You get the whole solid, with the steps on both sides. `solid.mirror(plane)`, with only a plane, still gives the image
of the whole solid. `plate - hole - hole.mirror(Plane.YZ)` stays as the short form, and mirrors the cut in the program.

### Not chosen

| Idea | Why not |
| --- | --- |
| `Solid.Hole(...)` | `Solid` is a shape, and a hole is not one |
| `plate.apply(hole, rim)` | one more word, and it does not go in one line with joins and cuts |
| `h = box.hole(...).tag("my_hole")` | a method gives a new solid and leaves `box` as it is. If it gave a handle, you would lose the solid with the hole. A name in quotes is also not checked by the editor |

## What the programs do

Measured on 2027-01-01, in a plate of 200 x 40 x 10 with the steps that CBF sends now. The program itself mirrored or
repeated them. Every volume was compared with the volume by hand.

| Step | SolidCraft 0.77.0 | MitCAD 0.98.0, `identical` |
| --- | --- | --- |
| mirror a cut, then change its diameter | right | right |
| mirror a join | right | right |
| mirror a cut with its chamfer | right | right |
| mirror a cut through everything, also the L of #98 | right | right |
| mirror two joins and a cut together | right | right |
| mirror a pattern | right | right |
| mirror a hole | right | right |
| row of a hole: through, with a countersink, or blind | right | right |
| row of a hole with a chamfer on its rim | right | right |
| row of a hole with thread | works, not calculated | works, not calculated |
| mirror or repeat a combine | right | **refused by MitCAD** |

So the limit of #60 stays in MitCAD: it cannot repeat a shape that has a hole or a fillet of its own.

## Several cuts

`plate - a - b - c` becomes three cuts, in the order of the model. Each cuts directly with its shape where the program
can do that, as in a pattern. The other shapes keep a combine, but each its own.

- Cuts stay together in one combine when a size of one of them follows a parameter. Another value can split the solid, and
  then SolidCraft misses a piece without a message, and MitCAD refuses the value.
- They also stay together from the first cut that splits the solid. CBF takes that cut back, and goes on with bodies.
- A shape with a hole or a fillet of its own stays a body with a combine.
- The warning about loose pieces must be about the solid at the end, and not about every cut.
- Joins stay together in one step, unless you choose one of them. `plate + a + b` may touch only through `b`.

## Different from CBPF

- CBPF writes `plate + Hole(d=5).on(plate.top, x=-40)`. Here the face and the place are in `Hole`, as in the method.
- CBPF writes `body.mirror(Plane.YZ, source=[...])`. Here it has the order of `pattern`.

## What it means for existing models

- Nothing in the text of a model. Volumes stay the same.
- The timeline changes: a cut for every hole, and a mirror of a cut.
- A later edit by hand in the CAD program can lose its face, because names change.
- `opening.mirror(...)` of a cut through everything now works in MitCAD. That is expected to solve #98.

## Not in this change

- `draft` and `shell` as a step that you repeat. #101 is about a drafted shape in MitCAD.
- Begin with a fillet or a chamfer. The first step stays a cut, a join or a hole.
- Steps inside a component (#72).

## Tests

- The clevis of #82: 62 x 46 x 37 mm and 19707.974 mm3, also after a change of its sizes.
- A plate with a row of holes with countersink and chamfer, with a count of 5, 3 and 5 again.
- The L of #98: 45520 mm3.
- Three cuts of which the first one splits a bar: four pieces, and one warning.
- One `Hole` in two plates of another thickness.
- A message for: a step that the solid does not have, a definition used twice, `plate - hole`, and a combine in MitCAD.

## Ready when

- The scenarios above are measured in both programs, and the measurements of this file are probes.
- Every example and every model of the catalog keeps its volume and its size.
- A fillet after a mirror works in MitCAD. #88 has a model where it stops with `Flip.shape`, and this change makes more
  models go that way.
