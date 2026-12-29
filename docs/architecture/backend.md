---
id: ARCH-BACKEND-01
title: A backend first writes all commands, and then runs them one by one
status: accepted
proven_by: [tests/integration/test_translate.py, tests/integration/test_forge.py, tests/integration/test_open_session.py]
---

# A backend first writes all commands, and then runs them one by one

**Problem.** When one piece of code decides which commands are needed and also talks to the
CAD program, you need that program to test anything. The two programs also work in a
different way, and that must not spread to the rest of CBF.

**Choice.** Every backend has the same two halves, and the same files.

| File | What it does | Needs the program |
| --- | --- | --- |
| `translate.py`, with `shapes.py` and `sketches.py` | a `Translator` writes all commands, as plain data | no |
| `builder.py` | a `Builder` runs them, and asks what only the program knows | yes |
| `names.py` | reads how the program names faces and edges | no |
| `backend.py` | starts and stops the program, measures, draws and saves | yes |

`backends/base.py` says what every backend offers. `Forge` uses only that, so it does not
know which program it has.

**Why the commands run one by one.** Some commands need an answer first: a fillet must know
which edges there are at that moment. Others need a look afterwards: a cut can leave loose
pieces. That is the work of the `Builder`. The translator only notes what to look for, in the
fields of `Command`.

**How CBF talks to a program.**

- SolidCraft has a Python library, so `backend.py` uses its session directly.
  A caller can give a session of a SolidCraft that is already open. Then CBF closes nothing,
  and builds only in a new design, so it never replaces work of the user.
  A number in a model has no unit of its own, and the program reads it in the unit of the
  design. So CBF sets the design to the unit that the model is meant in, which is mm.
- MitCAD has none. `connection.py` starts `mitcad-cli` and exchanges messages with it, and
  `design.py` asks and changes one open design.

**What does not belong here.** Where a shape is and what can be cut at once is the same for
every program, so that is decided earlier, in the [plan](planning.md).
