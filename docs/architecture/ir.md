---
id: ARCH-IR-01
title: The model tree knows sizes and structure, nothing else
status: accepted
proven_by: [CYL-02, BOX-02]
---

# The model tree knows sizes and structure, nothing else

**Problem.** In CBPF one class held the geometry, the position, the names, the
material and the suppression of a shape. Every new feature had to consider all
of them, and the knowledge spread over type checks in many files.

**Choice.** The IR is a tree of small nodes. There are three kinds:

- a shape that is made at once: a basic shape such as `Box`, a 2D shape such as `Circle`,
  or an `Extrude` or a `Loft` of 2D shapes;
- a placement, `Move`, `Rotate` or `Place`, with one child;
- an operation, such as `Cut` or `Fillet`, with its operands.

A node never changes after it was made. It does not know a CAD program, and it
does not know the frontend. A cut, an intersection, a fillet and a chamfer also keep
the line of the model file that made them, only for messages
([ARCH-PIECES-01](pieces.md)). A fillet names an edge by the shapes beside it
([ARCH-EDGE-01](edges.md)). `tests/structure/test_layers.py` checks the imports.

A `Component` stands above the solids: it has a name, and holds solids and other components
([ARCH-COMPONENT-01](components.md)). A solid itself has no name.

It can have a color and a
[material](materials.md).

**What does not belong here.** Suppression gets its own
place beside the tree when we need them. Anything that only one CAD program
needs belongs in the backend of that program.

**Numbers.** Every number enters through `ir/values.py`. A number that follows a
[parameter](parameters.md) is still a number there, and remembers its formula. The nodes do not know the
difference.
