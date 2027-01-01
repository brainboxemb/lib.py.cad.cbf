# Detailed design: steps

The ideas are in [steps](../architecture/steps.md). [How to read this](README.md).

### DESIGN-STEP-01. A step that you define first

| | |
| --- | --- |
| SolidCraft 0.77.0 | every command is a step with a name, and a pattern or a mirror takes those names |
| MitCAD 0.98.0 | the same, with an id for every feature |
| Choice | `Hole`, `Fillet` and `Chamfer` are objects, and the object is the name. CBF looks up which step of the program it became |
| Not chosen | names that the author writes; a typing mistake would only show in the CAD program |
| Shown by | [PROBE-PATTERN-07](../../probes/pattern_steps_solidcraft.py), [PROBE-PATTERN-08](../../probes/pattern_steps_mitcad.py) |

### DESIGN-STEP-02. The same definition twice

| | |
| --- | --- |
| SolidCraft, no probe | gives the second step another number |
| MitCAD, no probe | the same |
| Choice | **Refused** in one solid, because `pattern(hole, ...)` would not know which one. In another solid it is fine |
| Not chosen | the last one wins; the model would change without a message when somebody adds a line |
