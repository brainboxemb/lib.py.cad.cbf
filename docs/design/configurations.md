# Detailed design: configurations

The ideas are in [configurations](../architecture/configurations.md). [How to read this](README.md).

### DESIGN-CONFIGURATION-01. A table with a row for every configuration

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `config.configure` with a first row of its own, `config.row` and `config.activate`. A cell is a formula. A name has at most 128 characters |
| MitCAD 0.98.0 | native: `set_configurations` and `apply_configuration`. A closed table without options takes a formula for every parameter |
| Choice | use that. A column for every parameter that a configuration names or that differs, and in every row the whole value, also when it is the normal one |
| Not chosen | options with rules, as MitCAD has; SolidCraft has other rules, so a model would not be the same in both |
| Shown by | [PROBE-CONFIGURATION-01](../../probes/configuration_solidcraft.py), [PROBE-CONFIGURATION-02](../../probes/configuration_mitcad.py) |

### DESIGN-CONFIGURATION-02. A size that the user changes by hand

| | |
| --- | --- |
| SolidCraft 0.77.0 | the parameter changes and the table stays as it is; the program says that the design no longer matches |
| MitCAD 0.98.0 | the same, and then no row is the current one |
| Choice | leave that as it is. Choosing a configuration again gives its values back |
| Shown by | [PROBE-CONFIGURATION-01](../../probes/configuration_solidcraft.py), [PROBE-CONFIGURATION-02](../../probes/configuration_mitcad.py) |
