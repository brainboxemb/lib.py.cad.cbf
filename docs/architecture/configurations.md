---
id: ARCH-CONFIGURATION-01
title: A configuration is the same model file with other values
status: accepted
proven_by:
  - PROBE-CONFIGURATION-01
  - PROBE-CONFIGURATION-02
  - CONFIGURATION-01
  - CONFIGURATION-02
  - CONFIGURATION-03
  - CONFIGURATION-04
  - tests/unit/test_configurations.py
---

# A configuration is the same model file with other values

**Problem.** A part often comes in a few sizes, such as a spacer for M3, M4 and M5. With only
[parameters](parameters.md), whoever opens the design must know which numbers belong together.

**Choice.** `Configurations` puts names and values beside the model. Both programs have a table for that,
with a list from which you choose.

```python
model = Configurations(
    spacer,
    Configuration("M3", outside=7, bore=3.4),
    Configuration("M4"),
    active="M4",
)
```

- **It says only what is different.** What you leave out keeps the value of the file.
- **It belongs to the file that you build**, just as its parameters. A model that you import is only a shape.

## How it works

**The file runs once for every configuration.** A `Parameter` then takes the value of that configuration. It has
no name yet at that moment, so CBF knows it by the line that makes it. The tree gets a
`Configurations` node with a model for every row.

**There is one design**, made with the commands of the active configuration. The table goes after them.

**CBF compares the commands of every configuration** before it builds. They must have the same formulas and the
same plain numbers. So `cadmath.value(size)` cannot stay behind without a message. This needs no CAD program.

**What it does not see** is what a program does later. A fillet keeps the edges of the active configuration, and
does not know those of extra holes. This is the same when you change a parameter by hand.

**Not chosen**

- *A dictionary of values.* A name that you type wrong would then only show in the program.
- *A formula as the value of a configuration.* It is then hard to see which one is used, and a parameter can
  already have a formula.
- *One file for every size.* You then choose a file, and cannot change from one size to another in a design.
- *Building and measuring every configuration each time.* It finds that fillet, but every build then takes longer,
  and it needs extra designs in a program that somebody may have open.
