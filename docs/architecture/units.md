---
id: ARCH-UNITS-01
title: A model has no unit; the backend says what the numbers mean
status: accepted
proven_by: [UNITS-01, tests/unit/test_units.py]
---

# A model has no unit; the backend says what the numbers mean

**Problem.** One author draws in millimeters and another in inches. A CAD program has to
know what a size of 10 means, and it can have a unit of its own: SolidCraft reads 10 as
10 inches in a design in inches, and MitCAD always reads it as millimeters.

**Choice.** A number in a model is only a number, also in the tree. The backend has a
setting, `SolidCraft(units="in")` or `MitCad(units="in")`. Without it, a number is a
millimeter.

- `backends/units.py` turns the whole tree into millimeters, once, before the plan. The rest
  of a backend knows only millimeters, so a new shape needs nothing for this.
- It finds the lengths by their type in the tree: `Length`, `Point` or `Vector`. An angle and
  a direction have another type and stay the same.
- After the build, the design is set to the chosen unit. That changes what the user sees, and
  not the size.
- A length that follows a [parameter](parameters.md) gets the unit of the model in its formula, so you see
  `size: 3 in` in the design.
- A measurement comes back in the chosen unit, so it can be compared with the model. Only the mass
  is always in grams, and a density in g/cm³.

**What to know.** The model file does not say which unit it is in. Whoever builds it must
know that. All parts of one model have the same unit.
