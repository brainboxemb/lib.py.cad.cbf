---
id: ARCH-COMPENSATION-01
title: What the printer needs is apart from the clearance, and changes only what you choose
status: accepted
proven_by:
  - COMPENSATION-01
  - COMPENSATION-02
  - COMPENSATION-03
  - COMPENSATION-04
  - DOVETAIL-07
---

# What the printer needs is apart from the clearance, and changes only what you choose

**Problem.** Two printed parts that fit need room for two reasons: the design must be able to move, and the printer makes
parts too thick. In one number you cannot see which is which, and another printer then changes the design.

**Choice.** `clearance` stays the room of the design. `Compensation` says what a printer needs for one side, and `grow`
and `shrink` use it on a size.

```python
@component
class Pin:
    diameter = 10

    def build(self):
        return Cylinder(d=shrink(self.diameter, self.compensation), h=20)


PrintedPin = component(Pin, compensation=Compensation(0.1))
```

- **It is for one side**, because that is what you measure on a print, and what a wall moves. A diameter has two sides.
- **Nothing changes by itself.** The author says which sizes have to fit. A model without `grow` or `shrink` stays the
  same.
- **It is a property of a component**, beside its material. The design does not know the printer, so another file can give
  it. Without one `self.compensation` changes nothing, and `build()` needs no `if`.
- **A component in it does not take it over.** It can be a bought part, such as a screw.
- **It is not in the name of the part.** Two parts with one name and another shape are refused, as always.
- **`Dovetail` takes it for all its walls.** On a sloping wall, a change of the width alone is not the distance square to
  the wall.

**Considered.**

- A correction of the whole solid. The slicer does that, and it also changes what does not have to fit.
- One number for clearance and printer together. Then you cannot reuse the design on another printer.

[Parts that fit](../guide/parts-that-fit.md) says how to use the two, and how to find the values.
