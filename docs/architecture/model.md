---
id: ARCH-MODEL-01
title: A model file holds only the model
status: accepted
proven_by: [LOAD-01, LOAD-02]
---

# A model file holds only the model

**Problem.** A model that starts a CAD program itself is tied to that program. It
cannot be checked without CAD, and every model repeats the same code.

**Choice.** There are two sides:

- The model file imports from `cbf` and names its final shape `model`. It does not
  load, build, measure or choose a backend.
- `Forge` is the layer around it. It loads the file, holds the configured backend,
  starts and stops the CAD program, and builds.

The model file is run once and gives a model tree. Forge passes that tree to the
backend, so a backend never sees the file and the file never sees a backend.

**Different from CBPF.** CBPF also accepts a file without `model` and then collects
every shape that was not used in another shape. That needs hidden bookkeeping in
every operation. Here the name `model` is required.
Only in the `with` block of a [sketch](sketches.md) or a [component](components.md) CBF remembers what
is made.

A model file can use shapes of another one; see [importing](importing.md).
