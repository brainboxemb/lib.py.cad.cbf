# Detailed design: building with a CAD program

The ideas are in [the backend](../architecture/backend.md), [units](../architecture/units.md) and [the model file](../architecture/model.md). [How to read this](README.md).

### DESIGN-FORGE-01. CBF builds only in an empty design

| | |
| --- | --- |
| SolidCraft 0.77.0 | has no path, no change and nothing to redo when it is empty |
| MitCAD 0.98.0 | the same |
| Choice | look at those three, and refuse any other design |
| Not chosen | building in the design that is open; it could replace work of the user |
| Shown by | [PROBE-OPEN-01](../../probes/open_session_solidcraft.py), [PROBE-OPEN-02](../../probes/open_session_mitcad.py) |

### DESIGN-FORGE-02. Building again

| | |
| --- | --- |
| SolidCraft 0.77.0 | a new design has nothing of the one before |
| MitCAD 0.98.0 | the same |
| Choice | a new design for every build, so that many models can be built in one session |
| Shown by | [PROBE-CLEAR-01](../../probes/clear_design_solidcraft.py), [PROBE-CLEAR-02](../../probes/clear_design_mitcad.py) |

### DESIGN-FORGE-03. Sizes go to the program in millimeters

| | |
| --- | --- |
| SolidCraft 0.77.0 | reads a size in the unit of the design |
| MitCAD 0.98.0 | always reads millimeters |
| Choice | build in millimeters, and then set the unit that the user sees |
| Shown by | [PROBE-UNITS-01](../../probes/units_solidcraft.py), [PROBE-UNITS-02](../../probes/units_mitcad.py), [PROBE-OPEN-01](../../probes/open_session_solidcraft.py) |

### DESIGN-FORGE-04. Measuring, drawing and saving

| | |
| --- | --- |
| SolidCraft, no probe | native |
| MitCAD, no probe | native |
| Choice | the program does it; CBF calculates no volume and draws nothing |

### DESIGN-FORGE-05. A model file is Python

| | |
| --- | --- |
| Choice | CBF runs the file and takes `model` from it, before a CAD program starts |
| Not chosen | taking every shape that was not used, as CBPF does when there is no `model`; that needs hidden bookkeeping |

### DESIGN-FORGE-06. Reading along with the commands

| | |
| --- | --- |
| Both programs | give an answer to every command, in their own words |
| Choice | **CBF adds this**: `on_message` passes on every command and question with its answer, only when a caller asks for it. The words stay those of the program |
| Not chosen | writing a log file, or choosing what matters |

### DESIGN-FORGE-07. An error names the line in the model

| | |
| --- | --- |
| Both programs | say what is wrong in their own words, and do not know the model file |
| Choice | **CBF adds this**: every shape and operation keeps its line, and CBF puts that before the words of the program |
| Not chosen | the line of the last command only; that is often not where the mistake is |

### DESIGN-FORGE-08. Importing another model file

| | |
| --- | --- |
| Choice | `import knob` finds a file beside the model file, or else in the `import_paths` of the `proj.yml` beside that file, or in the `model_path` of Forge. The first folder that has it wins. Every load reads it again |
| Not chosen | a pattern for every folder, such as `models/*/cbpf` in `set_import_paths` of CBPF; naming the folder above them is enough |
