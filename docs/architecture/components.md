---
id: ARCH-COMPONENT-01
title: A component is a part with a name, which can be placed more than once
status: accepted
proven_by:
  - COMPONENT-01
  - COMPONENT-02
  - COMPONENT-03
  - COMPONENT-04
  - COMPONENT-05
  - PROBE-COMPONENT-01
  - PROBE-COMPONENT-02
---

# A component is a part with a name, which can be placed more than once

**Problem.** A design often has more than one part. As one solid you cannot move a part in the CAD
program, and you cannot see that four legs are the same leg.

**Choice.** You make a component in a `with` block, and place it like a solid.

```python
with Component("Table") as table:
    with Component("Top"):
        Box(800, 400, 20).at(z=410)
    with Component("Leg") as leg:
        Cylinder(d=40, h=400).at(z=200)
    leg.at(x=-350)
    leg.copy().at(x=350)

model = table
```

## What is in a component

- **What you make in the block belongs to it.** Something that you use to make another thing in the same
  block does not count itself. This is the rule of a [sketch](sketches.md), so there is only one rule to
  learn.
- **A solid that is left over counts too.** After `plate - hole.copy()`, `hole` is still there. CBF cannot
  know whether you want that.
- **Solids stay apart.** Two solids in a component are two solids in the CAD program. `+` makes one of them.
- **There is no separate assembly.** A component with components in it does the same.
- A block does not change what the block around it has. A plate of the outer component that you use in
  the inner one stays in the outer one.
- In `build()` of an [own shape](own-shapes.md) only the result counts, so nothing of it is left over.

`frontend/blocks.py` remembers what is made. When a block ends, also with an error, that is gone.

## When it is the same part

The name decides. Components with the same name must be equal, and then they are one part with more
places. That holds for `copy()`, and also for two blocks that make the same. When they differ, you
get an error with both lines.

So there is no `.instance()`, which CBPF needs because every call there makes another part. For two
equal parts that you want to change apart from each other in the CAD program, use two names.

The planner compares the parts after it placed all solids. So `at(z=30)` and `move(z=10).move(z=20)`
make the same part.

## What you cannot do with a component

`+`, `-`, `&`, `fillet` and other operations are refused. From the outside it is not clear what they
mean: change one place, or the part itself? The CAD programs do not agree either. SolidCraft makes a
separate part when you cut one place, and rounds all places when you round one. MitCAD refuses both.

## How it is built

A part is built once, around its own origin, and then placed. In the model tree a `Component` node holds
the solids and components in it. A `Move` or a `Rotate` around it gives the place. The planner does not
push those down to the solids, as it does [for a solid](planning.md), because then every place would be
another part.

A model that is only a solid is built as before, without a component.

## What others do

| Library | A part | The same part again |
| --- | --- | --- |
| build123d 0.15.0 | a shape with a `label`; a `Compound` with `children` | `copy.copy()` |
| CadQuery 2.8.0 | `Assembly().add(shape, name=...)` | `add` again, with another name |
| CBPF | `with Component(...)`, `@component`, `Assembly` | `copy()` or `.instance()` |

**Not chosen:** `table.add(leg)`, as in CadQuery. Then nothing is in a component by mistake. But you
write more, and it differs from a sketch.

## Later

- a decorator that makes a component of a class
- a color and a material
- `plate - knob`, `pattern` and `mirror` with a component, and joints
