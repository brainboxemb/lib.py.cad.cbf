---
id: ARCH-SCALE-01
title: scale multiplies sizes from the origin of the solid, and the CAD program does it
status: accepted
proven_by:
  - PROBE-SCALE-01
  - PROBE-SCALE-02
  - SCALE-01
  - SCALE-02
  - SCALE-03
---

# scale multiplies sizes from the origin of the solid, and the CAD program does it

**Problem.** A printed part shrinks, so it has to be a little larger. And some shapes, such as an ellipsoid,
are only a sphere with other sizes along its axes.

**Choice.** `scale` takes one factor, or a factor for each axis.

```python
part = knob.scale(1.02)
grip = Sphere(d=20).scale(x=2, z=0.5)
```

- **The origin of the solid stays where it is**, as with `rotate`. So a solid that you moved stays there,
  and with `anchor=Anchor.BOTTOM` a box grows from its bottom.
- You get another solid, as with `fillet`. A box stays a box, and its faces keep their names.
- `x`, `y` and `z` are the axes of the model, as in `move`. A box that you turned by 30 degrees and then
  scale along x gets slanted.

**Turning afterwards.** The programs only scale along their own axes, and CBF makes
[every shape at its place](planning.md). That fits together when the factors are equal, or when the solid
turns by quarters: then the factors change places. In the other cases the solid is made straight, scaled,
and moved to its place. That is one of the few moves in a design, and the command tells the reason.

**Which shape a face belongs to.** `pin - pin.scale(0.5)` has two shapes that were made with the same size at
the same place. So the plan remembers with every shape how it is scaled afterwards. Then `pin.top` is the
top of the large one only.

**Where a face is.** CBF calculates that, for a sketch or a hole on it. The middle of the face and the x of
the sketch move along. The direction square to it does not simply scale, because a slanted face turns.
Behind a wall, CBF also calculates how thick the wall became.

**Different from CBPF.** There the origin of the model stays by default, so a moved solid also moves away.
`origin=` and `ScalePivot` are not needed, because every shape has an origin. And it only took basic
shapes there.

**Considered.** Multiplying the sizes in the model, so that `Box(10, 10, 10).scale(2)` is a box of 20. Then
the design does not show that something was scaled, and it does not work for a factor for each axis.
