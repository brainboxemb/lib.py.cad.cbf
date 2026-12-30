# List the files that a model uses, without running it

## What it is for

A model such as the HUB75 center coupler uses four other files. CBF Editor should show them as soon as you open the
model, and which file uses which.

CBF knows this now only after it has run the model. An error stops the run, and then the files after that line are
missing. That is just when you want to look at them.

## How you write it

Nothing changes in a model. This is for a program around CBF:

```python
forge.list_files("models/hub75_center_coupler/hub75_center_coupler.py")
```

The answer has every file once, the model first. Each file says:

- where it is, and the `proj.yml` beside it, when there is one
- its imports, in the order of the lines: the line, the name, and the file that CBF found
- what is wrong: an import that is found nowhere, a name that two files have, a mistake in `proj.yml`, or a mistake in
  the Python text

A mistake is part of the answer and does not stop it. The other files are still there.

- **It runs nothing.** It only reads the text, so it is also safe for a file that you do not trust yet.
- **It finds the same file as a run**, because both use the same code to look for it.
- An editor can give the text of files that are not saved yet, as for a run.
- `cbf` itself and the modules of Python are left out.

Not part of it: files beside the model that nothing uses, and files that a model opens itself, such as a table with
sizes. An import inside a function or an `if` is in the list, also when a run would skip it.

## What the programs do

Nothing: no CAD program is needed.

A trial with the center coupler found the model and its four files, in 5 ms. In the Python inside CBF Editor it took
26 ms, and less than a second with starting that Python.

## Different from CBPF

`targets` in `proj.yml` there was a list of models that you wrote yourself. Here nobody writes a list, so it is never
old.

## What it means for existing models

Nothing.

## Tests

- A model that imports a file, which imports another one from a folder in `proj.yml`: three files, each with
  its imports.
- Two files that import each other: each is there once.
- An import that is not there, and a mistake in the text: the other files are still in the answer.
- A file that would write something when it runs: nothing is written.
- For every example, and the models of the scenarios about importing: every file that a run reads is in the answer.

## Ready when

- These tests pass, and the rule and the API definition are there.
- [How importing works](../architecture/importing.md) says that a list and a run use the same code.
