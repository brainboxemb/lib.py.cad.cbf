---
id: ARCH-SHELL-01
title: shell leaves walls, and a hollow shape has an inside
status: accepted
proven_by:
  - PROBE-SHELL-01
  - PROBE-SHELL-02
  - PROBE-SHELL-03
  - PROBE-SHELL-04
  - SHELL-01
  - SHELL-02
  - SHELL-03
  - SHELL-04
---

# shell leaves walls, and a hollow shape has an inside

**Problem.** You can cut a smaller box out of a box. But then you calculate its size and place, and
every round corner again for the inside. And the faces that this makes belong to the smaller box.

**Choice.** `shell` works as in CAD: say how thick the walls are, and which faces are open.

```python
case = Box(90, 60, 30)
case = case.fillet(5, Edges.along(Axis.Z))
case = case.shell(2, open=this.top)
```

- The walls lie inside the old faces, so the outer size stays the same.
- `open` is one face, a list of faces, or nothing. Then the solid is closed all around. There is no
  default face, so the model always shows what is open.
- You get another solid, as with [`hole`](holes.md). A box stays a box.

**The inside.** A hollow shape has an `inside`, with the same faces as the shape itself:

```python
case.fillet(0.5, Edges.between(this.side, this.top))         # the outer rim
case.fillet(0.5, Edges.between(this.inside.side, this.top))  # the inner rim
case.fillet(0.5, Edges.around(this.top))                     # both
case.fillet(1.5, Edges.around(this.inside.bottom))           # around the floor
case.hole(this.inside.bottom, d=3)                           # through the floor
```

- An open face is still there: it is what is left of it around the opening, so the edge of the wall.
  It has no inside.
- `side` is only the outside, and `inside.side` only the inside. Both have their round corners.
- A sketch or a hole on a face inside is as you see it from inside. On the floor, x goes to the right
  and y to the back, as on a top. A sketch goes up from the floor, and a hole goes down.

**Round first, then shell.** The program makes the corners inside fit: with a corner of 5 and a wall
of 2, the inside gets 3. When you round the outside after `shell`, the corner inside stays sharp, and
the wall gets thinner there: 0.8 mm is left of 2.

**A wall that breaks.** A fillet or a chamfer that is too large can reach the hollow. SolidCraft refuses
that. MitCAD makes a solid that crosses itself, without an error. So in MitCAD, CBF measures the
distance from the new faces to those inside, and refuses it when nothing is left between them.

**How the names are read.** Both programs name a face inside after the face outside. So our reference is
that face, with a mark that it is the inside. See [edges](edges.md) for how names are read.

**Differences that stay.** Where only a part of a solid has no room for walls, MitCAD can leave that part full,
while SolidCraft refuses. A chamfer of upright edges that cuts slits in the corners is refused by MitCAD and made by
SolidCraft.

**Considered.** The top as the default for `open`, as in CBPF. It is short, but the reader has to know it.
