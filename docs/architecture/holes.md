---
id: ARCH-HOLE-01
title: hole drills in a face, and the CAD program knows that it is a hole
status: accepted
proven_by:
  - PROBE-HOLE-01
  - PROBE-HOLE-02
  - PROBE-HOLE-03
  - PROBE-HOLE-04
  - PROBE-HOLE-05
  - PROBE-HOLE-06
  - HOLE-01
  - HOLE-02
  - HOLE-03
  - HOLE-04
  - HOLE-05
  - PROBE-THREAD-01
  - PROBE-THREAD-02
---

# hole drills in a face, and the CAD program knows that it is a hole

**Problem.** You can cut a hole with a cylinder. But then you calculate the place and the length of
that cylinder, and a countersink takes a cone as well. In the design it is a cut, and not a hole.

**Choice.** `hole` works as in CAD: choose a face, say where, and give the sizes.

```python
plate = Box(60, 40, 10)

plate.hole(this.top, d=5, at=(10, 0))
plate.hole(this.top, d=5, at=[(-20, 0), (20, 0)], head=Countersink(10))
plate.hole(this.front, d=3, depth=8)
```

- `this` is [the shape that you work on](edges.md#the-shape-that-you-work-on); `plate.top` works too.
- `at` is a place on the face, the same as in a [sketch](sketches.md) on that face.
- Without a `depth` the hole goes through everything below the face.
- `depth` always starts at the face, also with a head. It ends at the flat bottom, or
  where the point of the drill begins (`bottom=DrillPoint()`).
- You get another solid, as with [`fillet`](edges.md). A box stays a box, so you can go on with
  `holed.top`.

**A tapped hole.** `Thread("M6")` takes the place of `d`. The name says what you need, and the program
knows the sizes that belong to it. So the bore is not the same in both programs, unless the groove
is drawn with `modeled=True`. The name is always in millimeters, also when the
[numbers of the model](units.md) are not.

**A hole as a step.** `plate + Hole(this.top, d=5)` is the same hole, and then it has a [name](steps.md). So you can repeat
it, mirror it, and choose its rim with `hole.side`.

**A hole or a cylinder?** Both stay. Use `hole` for what you would drill, and a cylinder for a hole that is not square
to a face.

**The start must be on the face.** Above a groove, SolidCraft measures the depth from the bottom of
the groove and MitCAD from the face. So the same model would give two solids. CBF asks the
program where the face is, and refuses a center that is not on it. It can only do that while it
builds, because the tree does not know what earlier cuts left of a face.

**What the program gets.** A sketch on the face with a point for every hole, and one hole command.
In a mirror image the plane of the sketch would be inside out. So CBF turns it back, and mirrors
the points.

**Considered.** A hole as a shape that you subtract. It would need a length, and it could not know
which face it starts in.
