# Detailed design: patterns

What the CAD programs can do themselves, what CBF chose, and why. The idea behind patterns is in
[the architecture](../architecture/patterns.md). All probes are in [the index](probes.md).

CBF should work the way you do in CAD. So every choice says whether the program does it itself:

- **Native**: one command of the program does this.
- **CBF adds this**: the program cannot do it in one command, and CBF does something for it.
- **Refused**: not every program can do it, or it does not fit how CBF works, and CBF says so.

**The version** behind the name of a program is the one that the probe of that choice ran with. Without
a probe it says that it was not measured. When a program gets a
new version, run its probes again. If an answer changes, [the index](probes.md) leads from the
probe to this page, and the choice has to be looked at again.

## Which choice belongs to which function

| Function | Definition | Choices |
| --- | --- | --- |
| `solid.pattern(...)` | [API-PATTERN](../../api/solid/operations/pattern.yml) | 1, 2, 3, 4 |
| `profile.pattern(...)`, on a sketch | [API-PROFILE-PATTERN](../../api/sketch/operations/pattern.yml) | 5, 6, 7, 8, 9 |
| `Linear` | [API-LINEAR](../../api/geometry/linear.yml) | 2, 3, 5, 10 |
| `Rectangular` | [API-RECTANGULAR](../../api/geometry/rectangular.yml) | 2, 3, 4, 5 |
| `Circular` | [API-CIRCULAR](../../api/geometry/circular.yml) | 2, 3, 5 |

## A pattern of a solid

### 1. A pattern repeats bodies, and one cut uses them all

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `solid.pattern.rectangular` and `solid.pattern.circular` with `bodies` |
| MitCAD 0.98.0 | native: `rectangular_pattern` and `circular_pattern` with `bodies` |
| Choice | the program makes the copies; one combine uses the first body and all copies |
| Not chosen | repeating the cut itself; then CBF must know the history of a solid |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) |

### 2. `skip` leaves out a place

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `skip`, where the first copy is 2 |
| MitCAD 0.98.0 | native: `suppressed_elements`, where the first copy is 1 |
| Choice | `skip` counts from 0, as `range` does; in a grid it is a number along each direction, because the programs do not count a grid in the same order |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) |

### 3. `skip` with the first place

| | |
| --- | --- |
| SolidCraft 0.76.0 | refuses it: the original always stays |
| MitCAD 0.98.0 | refuses it too |
| Choice | **CBF adds this**: it makes the original at another place, in a corner that is not left out, and the pattern goes back from there. It stays one native pattern |
| Not chosen | refusing it; then the author must choose another origin, as you do in CAD |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py), [PROBE-PATTERN-02](../../probes/pattern_mitcad.py) |

### 4. `skip` with all corners of a grid

| | |
| --- | --- |
| SolidCraft 0.76.0, MitCAD 0.98.0 | cannot do this in one pattern: the original always stays, and it is always in a corner |
| Choice | **CBF adds this**: a pattern for every place along the first direction, joined |
| Not chosen | refusing it, and letting the author write two patterns |
| Shown by | [PROBE-PATTERN-01](../../probes/pattern_solidcraft.py) and [PROBE-PATTERN-02](../../probes/pattern_mitcad.py), for the original that always stays |

## A pattern on a sketch

### 5. A pattern repeats curves

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `sketch.pattern.rectangular` and `sketch.pattern.circular` |
| MitCAD 0.98.0 | native: `sketch.rectangular_pattern` and `sketch.circular_pattern` |
| Choice | the program makes the copies, and the design has a pattern that you can edit |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

### 6. `skip` on a sketch

| | |
| --- | --- |
| SolidCraft 0.76.0 | the command has no option for it; deleting a copy takes the pattern apart |
| MitCAD 0.98.0 | the command has no option for it; a copy can be removed afterwards, and the pattern remembers that |
| Choice | **Refused**, for every layout |
| Not chosen | making the copy a construction line in SolidCraft and removing it in MitCAD. It works, but it is not how you would do it in CAD |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

### 7. A pattern of a pattern on a sketch

| | |
| --- | --- |
| SolidCraft 0.76.0 | native |
| MitCAD 0.98.0 | refuses it |
| Choice | **Refused** in both, so that a model works in every program |
| Not chosen | drawing the copies of the first pattern one by one |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

### 8. A pattern of a shape with a hole, such as a ring

| | |
| --- | --- |
| Both programs, not measured | repeat curves, but CBF puts a hole in [a sketch of its own](../architecture/sketches.md) |
| Choice | **Refused** |
| Not chosen | drawing all copies one by one, without a pattern |
| Shown by | not measured; it follows from how CBF draws a hole |

### 9. More than 500 copies on a sketch

| | |
| --- | --- |
| SolidCraft 0.76.0 | refuses more than 500 |
| MitCAD 0.98.0 | native: 501 copies work |
| Choice | **Refused** in both, so that a model works in every program |
| Not chosen | drawing all copies one by one, without a pattern |
| Shown by | [PROBE-PATTERN-03](../../probes/pattern_sketch_solidcraft.py), [PROBE-PATTERN-04](../../probes/pattern_sketch_mitcad.py) |

## The layouts

### 10. `within` in place of a count

| | |
| --- | --- |
| SolidCraft, not measured | its description says that it can fill a length, with `spacing_extent` |
| MitCAD, not measured | it knows `extent` and `to_object` for a solid |
| Choice | **CBF adds this**: it calculates the count, and the program gets a normal count and step |
| What to know | in the CAD program you see the count, and not the length |
