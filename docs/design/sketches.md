# Detailed design: sketches

The ideas are in [sketches](../architecture/sketches.md). For patterns on a sketch see [patterns](patterns.md). [How to read this](README.md).

## Drawing

### DESIGN-SKETCH-01. A sketch lies on a plane that CBF gives

| | |
| --- | --- |
| SolidCraft, no probe | takes an origin and two directions |
| MitCAD, no probe | takes an origin and two directions |
| Choice | always give all three, because the programs have a different XZ plane |

### DESIGN-SKETCH-02. A 2D shape is drawn at its place

| | |
| --- | --- |
| SolidCraft, no probe | native: `sketch.circle.center` and `sketch.line` |
| MitCAD, no probe | native: a circle, and lines between points |
| Choice | a circle, or four lines. CBF calculates the points, so `at`, `move` and `rotate` give no command |

### DESIGN-SKETCH-03. Arcs and round corners

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: an arc through three points, and a corner chosen with the curves beside it |
| MitCAD 0.98.0 | native: the same, and a corner chosen with its point |
| Choice | the program calculates them; CBF gives only points and a radius |
| Not chosen | calculating them in CBF |
| Shown by | [PROBE-OUTLINE-01](../../probes/outline_solidcraft.py), [PROBE-OUTLINE-02](../../probes/outline_mitcad.py) |

### DESIGN-SKETCH-04. One round corner in an outline of two segments

| | |
| --- | --- |
| SolidCraft 0.76.0 | cannot tell which corner, because both curves meet twice |
| MitCAD 0.98.0 | native |
| Choice | **Refused** in SolidCraft, with the advice to draw one segment in two parts |
| Shown by | [PROBE-OUTLINE-01](../../probes/outline_solidcraft.py), [PROBE-OUTLINE-02](../../probes/outline_mitcad.py) |

### DESIGN-SKETCH-05. A segment gives its name to a face

| | |
| --- | --- |
| SolidCraft 0.76.0 | the face holds the id of the line |
| MitCAD 0.98.0 | the face holds the id of the line |
| Choice | the author names a segment, and CBF remembers which line that is |
| Not chosen | a number for each segment; it changes when one is added before it |
| Shown by | [PROBE-SKETCH-01](../../probes/sketch_faces_solidcraft.py), [PROBE-SKETCH-02](../../probes/sketch_faces_mitcad.py) |

## From a sketch to a solid

### DESIGN-SKETCH-06. Joined shapes are one sketch

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: an extrude takes all areas, and gives one body |
| MitCAD 0.98.0 | an extrude wants to know which areas. Areas that are apart become a body each |
| Choice | all shapes in one sketch. **CBF adds this** in MitCAD: it asks for the areas, and joins the bodies |
| Not chosen | finding the areas in CBF |
| Shown by | [PROBE-SKETCH-03](../../probes/crossing_shapes_solidcraft.py), [PROBE-SKETCH-04](../../probes/crossing_shapes_mitcad.py) |

### DESIGN-SKETCH-07. A hole is a sketch of its own

| | |
| --- | --- |
| SolidCraft, no probe | can tell which area of a sketch is a hole |
| MitCAD, no probe | does not tell |
| Choice | **CBF adds this**: a second sketch and a cut, or an intersection for `&`. It also works for a hole that crosses the outline |
| Not chosen | one sketch with the hole in it, as you often do in CAD; that needs another way when the hole crosses the outline |

### DESIGN-SKETCH-08. A drawing that crosses the axis of a revolve

| | |
| --- | --- |
| SolidCraft, no probe | refuses it |
| MitCAD, no probe | refuses it |
| Choice | **Refused**, by the program itself |
