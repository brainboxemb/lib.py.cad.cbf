---
id: ARCH-STEP-01
title: A step can be defined first, and that definition is its name
status: accepted
proven_by:
  - PROBE-PATTERN-07
  - PROBE-PATTERN-08
  - PROBE-MIRROR-05
  - PROBE-MIRROR-06
  - PROBE-HOLE-05
  - PROBE-HOLE-06
  - STEP-01
  - STEP-02
  - STEP-03
  - PATTERN-07
  - PATTERN-08
  - MIRROR-05
---

# A step can be defined first, and that definition is its name

**Problem.** A step is a line in the timeline of the CAD program: a cut, a join, a hole, a fillet or a chamfer. To repeat
or mirror one, an author must be able to name it. A cut has the name of its shape. A hole and a chamfer had only the solid
after them, so two kinds of names stood in one list.

**Choice.** `Hole`, `Fillet` and `Chamfer` describe a step without a solid, and `+` adds it:

```python
hole = Hole(this.top, d=5, at=(-40, 0), head=Countersink(10))
rim = Chamfer(1, Edges.between(this.bottom, hole.side))

finished = plate + hole + rim

row = finished.pattern([hole, rim], Linear(5, x=20))
both = finished.mirror([hole, rim], Plane.YZ)
```

- `+` with a solid adds material. `+` with a definition does the step. `plate - hole` is refused, because then you
  would not know whether `+` or `-` makes the hole.
- `plate + Hole(...)` is the same model as `plate.hole(...)`. The definition only calls the method.
- `this` is the solid that gets the step, at that moment. So one definition works in plates of another thickness.
- `hole.side` is the wall of the hole, also when the solid moved, was mirrored, or has a row of them.
- A definition can be in one solid only once. Otherwise its name would mean two steps.

**How a step gets its name.** The definition remembers the nodes that were made of it. A node is a value that never
changes, so nothing of this is in the tree, and a model that uses a definition is equal to one that does not.
`pattern` and `mirror` look up the named steps in the timeline of the solid, and give them in the order of that timeline.

**What the program does.** `pattern` and `mirror` with steps become one command of the program, which repeats those steps.
So a change of the first one changes all of them.

**Considered.**

- `Solid.Hole(...)`: `Solid` is a shape, and a hole is not one.
- `plate.apply(hole, rim)`: one more word, and it does not go in one line with joins and cuts.
- A name in quotes, as in `tag("my_hole")`: the editor does not see a typing mistake in it.
