---
id: ARCH-IMPORT-01
title: A model file imports another one by its name
status: accepted
proven_by: [LOAD-03, LOAD-04, tests/integration/test_forge.py]
---

# A model file imports another one by its name

**Problem.** A knob that you made once must fit in every model. Without imports you copy the
code, and then a change must be made in every copy.

**Choice.** Ordinary Python, without a function or setting of CBF.

```python
import star_knob

knob = star_knob.StarKnob(bore=12).at(x=40)
```

`from star_knob import StarKnob` works too, and so does a function instead of a class.

- **Where CBF looks:** beside the file that has the import, and in the folder above it. There it takes
  `star_knob.py`, or `star_knob/model.py`. So models that each have a folder of their own, as in
  the catalog, find each other by the name of the folder.
- **An imported file finds its own files.** The search starts at the file that has the import, not at the
  model that you build. So a file means the same, whoever uses it.
- **Two files with that name** give an error with both places, and CBF does not guess.
- **A file of yours comes before a Python module** with the same name, except `cbf`. Only your model
  files see it; other modules still get the one of Python.

**The line `model = ...`** in the imported file runs too. It only describes a shape, and nothing of it
goes to the CAD program unless your own `model` uses it. So a file can be a model and a part of
other models at the same time.

**Every load reads all files again**, and runs each one once. A change in the knob is there the next
time that you build, also when the program that loads the models keeps running.

**A mistake names two lines:** the one in your model, and the one in the other file.

```text
model.py, line 3: star_knob/model.py, line 11: diameter must be greater than 0, got -1.
```

When the CAD program refuses something later, only the line in the other file is known.

**How it works.** Python looks up the function behind `import` in the file that runs. CBF gives every
model file its own, which looks for model files first. Nothing changes for the rest of Python: no
search path, and no list of loaded modules.

**Different from CBPF.** There you give the folders to search with `set_import_paths()`. All files in
them share one list of names, so two models cannot both have a `sizes.py`.

**Limits.** No dots: `import knob.parts` and `from . import knob` do not find model files.
