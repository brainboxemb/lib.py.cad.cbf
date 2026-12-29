# Detailed design: mirror

The ideas are in [mirror](../architecture/mirror.md). [How to read this](README.md).

### DESIGN-MIRROR-01. The program mirrors a body

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `solid.mirror` with `bodies` and a plane |
| MitCAD 0.98.0 | native: `mirror` with `bodies` and a plane |
| Choice | the program makes the image. With the shape itself in the same join or cut, one combine uses both |
| Not chosen | the option of both programs to join at once; it joins only what touches |
| Shown by | [PROBE-MIRROR-01](../../probes/mirror_solidcraft.py), [PROBE-MIRROR-02](../../probes/mirror_mitcad.py) |

### DESIGN-MIRROR-02. Only the image of a solid

| | |
| --- | --- |
| SolidCraft 0.76.0 | a mirror keeps the first body; `solid.remove` takes it away |
| MitCAD 0.98.0 | the same, with `remove_body` |
| Choice | **CBF adds this**: it removes the first body after the mirror, as you would in CAD |
| Not chosen | always giving both; then you cannot use the image of a hole alone |
| Shown by | [PROBE-MIRROR-01](../../probes/mirror_solidcraft.py), [PROBE-MIRROR-02](../../probes/mirror_mitcad.py) |

### DESIGN-MIRROR-03. A 2D shape and its image

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `sketch.mirror`, also for lines on or across the mirror line |
| MitCAD 0.98.0 | native: `sketch.mirror`, the same |
| Choice | the program mirrors the curves, and the design keeps them tied together |
| Shown by | [PROBE-MIRROR-03](../../probes/mirror_sketch_solidcraft.py), [PROBE-MIRROR-04](../../probes/mirror_sketch_mitcad.py) |

### DESIGN-MIRROR-04. Only the image of a 2D shape, or a mirror together with a pattern

| | |
| --- | --- |
| SolidCraft 0.76.0 | can mirror a pattern and repeat a mirror; always keeps the first curves |
| MitCAD 0.98.0 | the same |
| Choice | **CBF adds this**: it draws the image at its place, because it calculates the points of every 2D shape anyway (DESIGN-SKETCH-02) |
| Not chosen | drawing the first shape and deleting it; and one command that works on the result of another, which makes the link with named lines hard to follow |
| Shown by | [PROBE-MIRROR-03](../../probes/mirror_sketch_solidcraft.py), [PROBE-MIRROR-04](../../probes/mirror_sketch_mitcad.py) |
