---
id: ARCH-SPLIT-01
title: A split gives two sides, and the author chooses one by its place
status: accepted
proven_by:
  - PROBE-SPLIT-03
  - PROBE-SPLIT-04
  - SPLIT-01
  - SPLIT-02
  - SPLIT-03
---

# A split gives two sides, and the author chooses one by its place

**Problem.** After `a - b` a solid can be several pieces, and an author may need one of them. Or a
part has to be printed in two halves. The names and the order of the pieces come from the CAD program,
so a model cannot rely on them.

**Choice.** `solid.split(plane)` gives two sides, `positive` and `negative`. You choose by place, so the
choice stays the same in every program and when the model changes.

```python
halves = clamp.split(Plane.XY)

model = halves.positive.move(z=20) + halves.negative
```

- The positive side is the one that the plane faces: +Z for XY, -Y for XZ and +X for YZ. A flat face of
  a shape is a plane too, as in [`mirror`](mirror.md), and it faces outward. That is also how you split
  under an angle.
- The plane lies in the coordinates of the model, not of the solid.
- A side is a solid like any other. It can be several loose pieces, and what you do next works on all of
  them.
- The faces keep their names and their place. So `halves.positive.top` has its middle where that of the
  whole solid was.

**A side is only made when you ask for it.** `split` itself gives no solid. Otherwise, in a
[component](components.md), the side that you do not use would be in the design too.

**A plane that misses is refused**, also for the side with all the material. Both programs do that. Often
it is a mistake in a size, and a silent answer would hide it.

**How the programs do it.** Both have a command for it.

| | SolidCraft | MitCAD |
| --- | --- | --- |
| Keep a side of one piece | works | works |
| Keep a side of several pieces | refused | works |
| Split into all pieces | works | works |

So in SolidCraft, CBF splits into all pieces and removes those on the other side. A piece never crosses the
plane, so its center of mass tells the side. The largest piece keeps the name of the body, and that can be
the wrong one. Then CBF gives the name to the side that stays.

**Limit.** When you use both sides, the design has the solid twice, each with a split of its own. The sides
can be moved apart before they are used, and CBF makes [every shape at its place](planning.md).

**Considered.** An intersection with a cube that covers one side. The result is the same, but the design
then shows a cube with a size that nobody chose.

**Different from CBPF.** There is no `keep=`, because `split(plane).positive` says the same. There, a side
could only be moved, and only of a box.
