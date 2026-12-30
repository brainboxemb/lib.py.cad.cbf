---
id: ARCH-IMPORT-01
title: A model file imports another one by its name
status: accepted
proven_by: [LOAD-03, LOAD-04, LIST-01, LIST-02, tests/integration/test_forge.py]
---

# A model file imports another one by its name

**Problem.** A knob that you made once must fit in every model. Without imports you copy the
code, and then a change must be made in every copy.

**Choice.** Ordinary Python, and a small file beside the model when it uses models from another place.

```python
import star_knob

knob = star_knob.StarKnob(bore=12).at(x=40)
```

`from star_knob import StarKnob` works too, and so does a function instead of a class.

CBF looks for `star_knob.py` in this order:

1. **Beside the file** that has the import. Files that belong together find each other without a
   setting, and an imported file finds its own files first.
2. **In Python itself**, for a module of the standard library such as `math`.
3. **In the folders of `proj.yml`**, when that file is beside the file with the import. The folders in
   them count too:

   ```yaml
   import_paths:
     - ../../../catalog.cad.cbf/models
   ```

4. **In the folder where it was found itself**, for a file that another one imported. A model of the
   catalog finds the others in the catalog, also when a model in another place uses it.
5. **In the model path** of Forge, also in the folders in it. A program that builds many models sets it
   once for all of them:

```python
forge = Forge(SolidCraft(), model_path="models")  # or a list of folders
```

```sh
python -m cbf models/table/table.py --model-path models
```

A folder for each model works well, as in `models/star_knob/star_knob.py`. Two models can each have
their own `sizes.py`, because beside comes first.

**A `proj.yml` belongs to one model.** Its paths start at the file itself, so it can be in Git. It counts for
all files beside it, and for nothing else. When another model imports this one, this one still uses
its own `proj.yml`. So a model means the same when you open it and when you import it, and nobody has
to repeat the folders of the models that they use. A model without the file just works.

**The order of the folders counts**, in `proj.yml` and in the model path. The first one that has the
name wins, so a new version in your own folder can go before the one in the catalog. Two files with
one name inside the same folder have no order. Then you get an error with both places, because CBF
does not guess.

**Only `import_paths` can be in `proj.yml`**: a list with a line for each folder, or between brackets on
one line. CBF reads this small part of YAML itself, because it uses no other library.

**The line `model = ...`** in the imported file runs too. It only describes a shape, and nothing of it
goes to the CAD program unless your own `model` uses it. So a file can be a model and a part of
other models at the same time.

**Every load reads all files again**, and runs each one once. A change in the knob is there the next
time that you build, also when the program that loads the models keeps running.

**A [parameter](parameters.md) in the imported file** is an ordinary number in your model. Only the file that
you build gives parameters to the CAD program.

**A mistake names two lines:** the one in your model, and the one in the other file.

```text
table.py, line 3: star_knob.py, line 11: diameter must be greater than 0, got -1.
```

When the CAD program refuses something later, only the line in the other file is known.

**How it works.** Python looks up the function behind `import` in the file that runs. CBF gives every
model file its own, which looks for model files first. Nothing changes for the rest of Python: no
search path, and no list of loaded modules.

**A list of the files** that a model uses comes from `forge.list_files("table.py")`. It reads the text and
runs nothing, so an editor can show the files before a run, and also when the model has a mistake. A list
and a run use the same code to find a file (`finder.py`), so they do not disagree. The list
also has an import that a run would skip, for example inside an `if`.

**Different from CBPF.** `proj.yml` there also named the model, with `entry` or `targets`, because every
model was called `model.py`. Now the file of the model has its own name. `'.'` is not needed, because
beside always counts. `set_import_paths()` there needs a pattern for every kind of folder, such as
`models/*/cbpf`. All files share one list of names, so two models cannot both have a `sizes.py`.

**Not chosen:** `model.py` in every folder, with the name of the folder as the name of the model. Python
and other editors do not know that rule, and tabs and messages would all say `model.py`.

**Limits.** No dots: `import knob.parts` and `from . import knob` do not find model files.
