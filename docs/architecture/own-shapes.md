---
id: ARCH-OWN-01
title: An own shape is a class with sizes and build()
status: accepted
proven_by: [OWN-01, OWN-02, OWN-03, OWN-04, OWN-05]
---

# An own shape is a class with sizes and build()

**Problem.** A function that returns a solid is enough to make a shape with other sizes. But
its result is a combined solid without faces of its own. So after `knob = star_knob(bore=12)`
nobody outside the function can choose the rim of the hole.

**Choice.** An own shape is a class that extends `Solid`. The sizes are at the top, and `build()`
returns the solid.

```python
class Knob(Solid):
    diameter = 40
    bore = 10

    def build(self):
        head = Cylinder(d=self.diameter, h=16)
        hole = Cylinder(d=self.bore, h=20)
        self.top = head.top
        self.wall = hole.side
        return head - hole


knob = Knob(bore=12).at(x=40)
model = knob.chamfer(1, Edges.between(this.top, this.wall))
```

- **Every size has a default value**, so that `Knob()` always works. An unknown size is refused.
- **It is a solid like any other.** `at`, `copy`, `-`, `fillet` and `pattern` do what they do for a
  box. There are no other rules to learn.
- **Its origin is the origin of `build()`**, also when what `build()` returns was moved. Someone who
  uses a shape does not know which solid in it was the first.
- **A size can follow a [parameter](parameters.md)**: `Knob(diameter=size)`. A default value can
  be [a parameter itself](parameters.md#a-part-with-its-own-parameters).
- **A size is fixed when the shape is made.** `knob.bore = 12` afterwards is refused, because the
  shape would stay the same.

Without faces to keep, a function is still the shortest way.

## Faces

A face that `build()` keeps with `self` is a face of the own shape. It has the name that the author
chose, also behind `this`.

- **It follows the shape**, with `at`, `move`, `rotate`, `copy`, `mirror` and `pattern`. A hole in the
  top of a moved plate is where the plate is now.
- **Only faces.** A solid in it, such as `self.hole = hole`, is refused. It would not follow the shape.
  For use in `build()` itself, give it a name such as `self._hole`.
- **Rounded later.** After `case = case.fillet(5, ...)` the round corners belong to the sides, as for
  [a box](edges.md#ask-the-shape-as-it-is-at-that-moment).
- **Hollow.** After `case = case.shell(2, open=this.top)`, `this.inside.wall` is the inside of the wall. When
  `build()` itself makes only a part of the shape hollow, it keeps the face it needs, as in
  `self.floor = tray.inside.bottom`. See [shell](shell.md).

**How it works.** The [model tree](ir.md) does not know the class: it is the same as when you write the
solids without one. Only the name of a face changes. It says which shape is meant, in which own
shape, and where that own shape is now. The planner looks for the own shape first, and then
for the shape in it. So the faces of two equal knobs in one solid do not get mixed up. The part of a
CAD program does not know own shapes at all.

## What others do

| Library | An own shape | Its sizes |
| --- | --- | --- |
| build123d | a class that extends `BasePartObject` | parameters of its own `__init__`, which ends with `super().__init__(part)` |
| CadQuery | a function; cq_warehouse shows a class that extends `Solid` | the same |
| CBPF | a class with `@component` and `build()` | at the top of the class |

**Not chosen:** `__init__` with `super().__init__(...)`. The author then writes every size more than once.

## A part of a design

`@component` makes a [component](components.md) of a class. A class says what the shape is, and
a component what it is in a design. They are separate, so a component can use a class as it is.
