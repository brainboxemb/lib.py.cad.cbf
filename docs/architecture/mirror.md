---
id: ARCH-MIRROR-01
title: mirror gives an image, of a shape or of steps, and the CAD program makes it
status: accepted
proven_by:
  - PROBE-MIRROR-01
  - PROBE-MIRROR-02
  - PROBE-MIRROR-03
  - PROBE-MIRROR-04
  - PROBE-MIRROR-05
  - PROBE-MIRROR-06
  - MIRROR-01
  - MIRROR-02
  - MIRROR-03
  - MIRROR-04
  - MIRROR-05
---

# mirror gives an image, of a shape or of steps, and the CAD program makes it

**Problem.** Many parts have two equal halves. An author wants to describe one half. But turning
and moving never make a left hand of a right hand, so this needs a function of its own.

**Choice.** The shape stays, and you get a second one, as with [`copy`](copying.md).

```python
model = half + half.mirror(Plane.YZ)  # both halves
plate = plate - hole - hole.mirror(Plane.YZ)  # two holes

with Sketch(Plane.XY) as section:
    Circle(d=8).at(x=15).mirror(Axis.Y)  # two circles
```

- The mirror of a solid is a plane or a flat face. On a sketch it is the x or the y of the sketch.
- You get only the image. A function that joins both would not help for a hole.
- The origin is mirrored too, so `at` and `rotate` work on the image as on any shape.
- A face keeps its name. `half.mirror(Plane.YZ).right` is the image of the right side, and faces
  left. A box that you turned around has the same.

**Steps on both sides.** With [steps](steps.md) before the plane, you get the whole solid with those steps on the other side
too. First what, then how, as in `pattern`:

```python
body = plate + ear
body = body + boss
body = body - bore

model = body.mirror([ear, boss, bore], Plane.YZ)
```

The program repeats the steps, and not a body. When you change the ear in the program, the other ear follows.

**The program makes the image.** `half + half.mirror(...)` needs the half and its image. The plan
sees that the half is there already. So the program gets one mirror command, and nothing is made
twice. When only the image is used, the backend removes the first body afterwards.

| You write | What the program gets for a solid |
| --- | --- |
| `half + half.mirror(p)` | make, mirror, join |
| `plate - hole - hole.mirror(p)` | make the plate, cut the hole, mirror that cut |
| `body.mirror([ear, bore], p)` | make everything, mirror those steps |
| `half.mirror(p)` | make, mirror, remove the first |

A program that cannot do a step directly mirrors the body of it, and cuts or joins both at once. That is so in MitCAD for a
shape with a hole of its own, and for cuts that [stay together](cutting.md).

**On a sketch** the program mirrors the curves, and ties them to the first ones. It only does that
when both are in the drawing, and no pattern is in between. In the other cases CBF draws the image
at its place, as it does for a 2D shape that [moved](sketches.md).

**Drawing on an image.** The frame of a mirrored face would turn a drawing into its own image, and
text would be backwards. So CBF lets one direction point the other way. Seen from outside, y goes up
and x goes to the right, as far as that is possible.

**Edges.** A mirror is a layout with two places in the plan: the shape and its image. So the backend
finds the faces of an image in the same way as [those of a pattern](patterns.md#the-faces-of-a-pattern).

**What others do.** build123d has `mirror(objects, about=Plane.XZ)`, and CadQuery `Workplane.mirror()`
with the option `union`. CBPF has `body.mirror(Plane.YZ, source=[...])` for steps. CBF has the order of `pattern`.
