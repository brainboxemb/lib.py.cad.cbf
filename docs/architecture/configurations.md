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
- **It checks itself.** A wrong size in one configuration is easy to miss, because you see only the active one.
- **It belongs to the file that you build**, just as its parameters. A model that you import is only a shape.

## How it works

**The file runs once for every configuration.** A `Parameter` then takes the value of that configuration. It has
no name yet at that moment, so CBF knows it by the line that makes it. The tree gets a
`Configurations` node with a model for every row.

**There is one design**, made with the commands of the active configuration. The table goes after them.

**CBF then checks every configuration in two ways:**

1. *Before it builds*, it compares the commands of every configuration. They must have the same formulas and the
   same plain numbers. So `cadmath.value(size)` cannot stay behind without a message.
2. *While it builds*, it also builds every configuration as a model of its own. Then it chooses each one in the
   design, and compares what the program measures. That finds a fillet that does not know the edges of extra
   holes.

The second check makes extra designs. In a program that somebody has open CBF does not do that; there it only
chooses every configuration once, to see that nothing fails.

**Not chosen**

- *A dictionary of values.* A name that you type wrong would then only show in the program.
- *A formula as the value of a configuration.* It is then hard to see which one is used, and a parameter can
  already have a formula.
- *One file for every size.* You then choose a file, and cannot change from one size to another in a design.
