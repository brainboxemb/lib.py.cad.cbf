---
id: ARCH-IMPORT-01
title: A model file imports another one by its name
status: accepted
proven_by: [LOAD-03, LOAD-04, tests/integration/test_forge.py]
---

# A model file imports another one by its name

**Problem.** A knob that you made once must fit in every model. Without imports you copy the
code, and then a change must be made in every copy.

**Choice.** Ordinary Python, and one setting that says where your models are.

```python
import star_knob

knob = star_knob.StarKnob(bore=12).at(x=40)
```

`from star_knob import StarKnob` works too, and so does a function instead of a class.

CBF looks for `star_knob.py` in this order:

1. **Beside the file** that has the import. Files that belong together find each other without a
   setting, and an imported file finds its own files first.
2. **In Python itself**, for a module of the standard library such as `math`.
3. **In the model path**, also in the folders in it. You set it once for all your models:

```python
forge = Forge(SolidCraft(), model_path="models")  # or a list of folders
```

```sh
python -m cbf models/table/table.py --model-path models
```

A folder for each model works well, as in `models/star_knob/star_knob.py`. Two models can each have
their own `sizes.py`, because beside comes first.

**The order of the folders counts.** With `model_path=["workspace", "catalog"]`, a `star_knob.py` in the
workspace takes the place of the one in the catalog, also for the models in the catalog that import it.
So you can work on a new version and see it everywhere. Two files with one name inside the same
folder have no order. Then you get an error with both places, because CBF does not guess.

**The line `model = ...`** in the imported file runs too. It only describes a shape, and nothing of it
goes to the CAD program unless your own `model` uses it. So a file can be a model and a part of
other models at the same time.

**Every load reads all files again**, and runs each one once. A change in the knob is there the next
time that you build, also when the program that loads the models keeps running.

**A mistake names two lines:** the one in your model, and the one in the other file.

```text
table.py, line 3: star_knob.py, line 11: diameter must be greater than 0, got -1.
```

When the CAD program refuses something later, only the line in the other file is known.

**How it works.** Python looks up the function behind `import` in the file that runs. CBF gives every
model file its own, which looks for model files first. Nothing changes for the rest of Python: no
search path, and no list of loaded modules.

**Different from CBPF.** `set_import_paths()` there needs a pattern for every kind of folder, such as
`models/*/cbpf`. All files share one list of names, so two models cannot both have a `sizes.py`.

**Not chosen:** `model.py` in every folder, with the name of the folder as the name of the model. Python
and other editors do not know that rule, and tabs and messages would all say `model.py`.

**Limits.** No dots: `import knob.parts` and `from . import knob` do not find model files.
