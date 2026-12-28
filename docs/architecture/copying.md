---
id: ARCH-COPY-01
title: Using a shape twice takes an explicit copy
status: accepted
proven_by: [COPY-01]
---

# Using a shape twice takes an explicit copy

**Problem.** `plate - hole - hole.move(x=15)` makes a second hole without saying
so. The reader has to know that `move` returns a new shape. The reverse mistake is
silent too: `hole.move(x=15)` on a line of its own does nothing.

**Choice.** Every shape is used once. A cut, a move and a rotation use the shapes
they work on. A second use is refused, with the line number, until you write
`copy()`:

```python
model = plate - hole - hole.copy().move(x=15)
```

`copy()` does not use the shape, so it works before and after the first use.

**Different from CBPF.** CBPF has the same `copy()`, but does not require it:
`hole - hole.move(x=15)` is accepted there. It also refuses `copy()` after the shape
was cut away.

**Where it lives.** Only the frontend knows about use and copies. The model tree
just holds two cylinders, and the planner places each of them directly. A copy
costs no command in the CAD program.
