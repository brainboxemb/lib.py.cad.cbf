---
id: ARCH-MATERIAL-01
title: A component has a color and a material, which belong to the part
status: accepted
proven_by:
  - COMPONENT-08
  - COMPONENT-09
  - COMPONENT-10
  - PROBE-MATERIAL-01
  - PROBE-MATERIAL-02
---

# A component has a color and a material, which belong to the part

**Problem.** In a design of more parts you want to see which is which, and know what they weigh. The two
CAD programs keep color and material in different places, and have different materials of their own.

**Choice.** Both are given to a [component](components.md).

```python
petg = Material("PETG", density=1.27)

with Component("Leg", material=Materials.STEEL) as leg:
    ...

with Component("Knob", color="#ff8800", material=petg) as knob:
    ...

Knob = component(star_knob.StarKnob, color="#ff8800", material=petg)
```

- **They belong to the part.** All places of it have them. A part with another color is another part, so it
  needs another name.
- **They are for its own solids.** A component in it keeps its own. The same part can be in two other
  components, and it can have only one color.
- **They must do something.** A component with only components in it cannot have them.
- **Color and material are separate.** The same plastic comes in many colors.
- **A material is a name and a density**, so that a model means the same in every program. The
  density is in g/cm³, also when the model is in inches: that is what is on a data sheet.
- **A color is written as `#ff8800`**, and in no other way.

`measure` gives the mass in grams of each solid with a material. Without one there is no mass, because
the program would take a density that nobody chose.

## Known materials

`Materials` has the materials that both programs know, with the same density: `Materials.STEEL`. An
editor completes the name, and a misspelled one is an error. `PLA` is in it too. MitCAD calls that
`PLA Plastic`, and CBF looks it up there.

A list cannot have everything. PETG is in neither program, and oak has two densities. So for the rest an
author writes `Material(name, density=...)`.

A name as a text, `material="Steel"`, is refused. A misspelled name would then be a new
material, and CBF would not know its density.

## Materials of the program itself

Both programs have materials such as `Steel`, and do not let us change them. CBF looks there first:

- the name and the density are the same: use that one, with all its other properties.
- the density differs: make a new one with the density in its name, `Steel (7.9 g/cm³)`.

So the mass is always that of the model.

**Not chosen:** `Material("Steel")` without a density, which each program would fill in for itself.

## Later

Gloss, transparency, the color of one face, and other properties of a material.
