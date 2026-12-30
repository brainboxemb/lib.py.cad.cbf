# Detailed design: patterns

The ideas are in [patterns](../architecture/patterns.md). [How to read this](README.md).

## A pattern of a solid

### DESIGN-PATTERN-01. A pattern repeats the cut or the join

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.pattern.rectangular` and `solid.pattern.circular` with `features` |
| MitCAD 0.98.0 | native: `rectangular_pattern` and `circular_pattern` with `features` |
| Choice | the first shape is cut or joined, and the program repeats that step. So you see one hole and one pattern in the design, and the count can follow a parameter |
| Not chosen | bodies as copies and one combine with all their names, as before; that list does not grow |
| Shown by | [PROBE-PATTERN-07](../../probes/pattern_steps_solidcraft.py), [PROBE-PATTERN-08](../../probes/pattern_steps_mitcad.py) |

### DESIGN-PATTERN-11. When a pattern still repeats bodies

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `bodies`. It can also repeat a combine |
| MitCAD 0.98.0 | native: `bodies`. It refuses to repeat a combine |
| Choice | bodies for copies that are a solid of their own, and for an intersection. In MitCAD also for a shape that it cannot cut with directly, such as one with its own hole. There the count cannot follow, and CBF says so |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py), [PROBE-PATTERN-08](../../probes/pattern_steps_mitcad.py) |

### DESIGN-PATTERN-12. Several steps together, such as a hole and its chamfer

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `features` takes several steps |
| MitCAD 0.98.0 | native: the same |
| Choice | a list of steps, `beveled.pattern([hole, beveled], layout)`. CBF gives them in the order of the timeline |
| Not chosen | a block `with Feature(...)`: a step is there already, so it needs no new word |
| Shown by | [PROBE-PATTERN-07](../../probes/pattern_steps_solidcraft.py), [PROBE-PATTERN-08](../../probes/pattern_steps_mitcad.py) |

### DESIGN-PATTERN-02. `skip` leaves out a place

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `skip`, where the first copy is 2 |
| MitCAD 0.98.0 | native: `suppressed_elements`, where the first copy is 1 |
| Choice | `skip` counts from 0, as `range` does. In a grid it is a number along each direction, because the programs do not count a grid in the same order |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) |

### DESIGN-PATTERN-03. `skip` with the first place

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses it: the original always stays |
| MitCAD 0.98.0 | refuses it too |
| Choice | **CBF adds this**: it makes the original in a corner that is not left out, and the pattern goes back from there. It stays one native pattern |
| Not chosen | refusing it; then the author must choose another origin, as you do in CAD |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) |

### DESIGN-PATTERN-04. `skip` with all corners of a grid

| | |
| --- | --- |
| SolidCraft 0.77.0 | cannot do this in one pattern, because the original is always in a corner |
| MitCAD 0.98.0 | the same |
| Choice | **CBF adds this**: a pattern for every place along the first direction, joined |
| Not chosen | refusing it, and letting the author write two patterns |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) |

## A pattern on a sketch

### DESIGN-PATTERN-05. A pattern repeats curves

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `sketch.pattern.rectangular` and `sketch.pattern.circular` |
| MitCAD 0.98.0 | native: `sketch.rectangular_pattern` and `sketch.circular_pattern` |
| Choice | the program makes the copies, and the design has a pattern that you can edit |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

### DESIGN-PATTERN-06. `skip` on a sketch

| | |
| --- | --- |
| SolidCraft 0.77.0 | the command has no option for it; deleting a copy takes the pattern apart |
| MitCAD 0.98.0 | the command has no option for it; a copy can be removed afterwards, and the pattern remembers that |
| Choice | **Refused**, for every layout |
| Not chosen | a construction line in SolidCraft and removing the copy in MitCAD. It works, but it is not how you would do it in CAD |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

### DESIGN-PATTERN-07. A pattern of a pattern on a sketch

| | |
| --- | --- |
| SolidCraft 0.77.0 | native |
| MitCAD 0.98.0 | refuses it |
| Choice | **Refused** in both, so that a model works in every program |
| Not chosen | drawing the copies of the first pattern one by one |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

### DESIGN-PATTERN-08. A pattern of a shape with a hole, such as a ring

| | |
| --- | --- |
| SolidCraft, no probe | repeats curves |
| MitCAD, no probe | repeats curves |
| Choice | **Refused**, because CBF puts a hole in a sketch of its own (DESIGN-SKETCH-07) |
| Not chosen | drawing all copies one by one, without a pattern |

### DESIGN-PATTERN-09. More than 500 copies on a sketch

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses more than 500 |
| MitCAD 0.98.0 | native: 501 copies work |
| Choice | **Refused** in both, so that a model works in every program |
| Not chosen | drawing all copies one by one, without a pattern |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

## The layouts

### DESIGN-PATTERN-10. `within` in place of a count

| | |
| --- | --- |
| SolidCraft, no probe | its description says that it can fill a length, with `spacing_extent` |
| MitCAD, no probe | it knows `extent` and `to_object` for a solid |
| Choice | **CBF adds this**: it calculates the count, and the program gets a normal count and step. In the design you see the count, and not the length |
