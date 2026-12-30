# How to develop CBF

## Set up

```sh
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev,solidcraft]'
```

On Windows the program is `.venv\Scripts\python`. This is enough for all tests
that need no CAD program.

SolidCraft: its Python library downloads the matching program the first time.
MitCAD: install version 0.98.0 and put `mitcad-cli` on the PATH, or set
`CBF_MITCAD_CLI` to its path.

## From issue to pull request

1. Start with an issue: what should CBF be able to do, and what is not part of it.
2. Make a new branch from `main` with the number of the issue in its name, such as
   `6-outline-revolve`.
3. Turn the issue into the pull request, so that both have one number and one discussion.
   With the REST API of GitHub: `POST /repos/{owner}/{repo}/pulls` with `issue`, `head` and
   `base`. Then write in the description what was built and how it was checked.
   Does someone who writes models notice the change? Then
   [write it in the changelog](#write-it-in-the-changelog), in the same pull request.
4. After merging, do not use the branch again. The next change starts with a new branch from
   `main`. An old branch mixes merged work with new work, and is confusing to check out.
   GitHub [removes the branch](tools/docs/cleanup.md) by itself.

## Check your work

```sh
python check.py library                     # style, unit tests, rules, references
python check.py library unit                # one part, such as integration or rules
python check.py library rule CUT-01         # one rule and its scenarios
python check.py library --cad all           # everything, and measure in both CAD programs
python check.py library measure --cad all   # only the measurements
python check.py library measure --cad all --new   # only the models that differ from last time
python -m tools.times library               # how long the last check took
python check.py library rule CUT-01 --cad mitcad
python check.py library probe EDGE --cad all     # probes with EDGE in their id
python check.py library examples --cad all       # build and draw the examples
python check.py library examples plate --cad mitcad
python check.py library examples placement --cad all   # one category
python check.py library open --cad all      # build in the programs that you opened yourself
```

The parts are `style`, `complexity`, `unit`, `integration`, `structure`, `rules` and `trace`, and with
a CAD program also `measure`. `open` never runs by itself; see
[A new version of a CAD program](tools/docs/testing.md#a-new-version-of-a-cad-program). [How we test](tools/docs/testing.md) explains the kinds of tests.

`--new` builds a model only when CBF sends other messages for it than the last time, and
leaves out the scenarios with `@full`. Measure once without it first. A pull request on
GitHub does the same; after the merge everything is built.
[How that works](runner/docs/memory.md).

A good run prints one line per part. A bad run prints the scenario, what we
expected and what we got. The full output is in `build/library/logs`. A
[complexity warning](tools/docs/complexity.md) does not fail the check: split the file, or
write in its header why it is larger.

`examples` writes the page `build/examples/index.html`: every example with its code, the
pictures and measured values of both CAD programs, and the commands we sent. It fails when
the programs do not agree, unless the example
[says why](tools/docs/output.md#when-the-programs-do-not-agree). Next to the page every example has a folder:

| File | What it is |
| --- | --- |
| `model.json` | the model tree (IR), the same for both programs |
| `solidcraft/plate.sc`, `mitcad/plate.mitcad` | the design, to open in the program |
| `solidcraft/plate.step`, `mitcad/plate.step` | the shape, for any CAD program |
| `*/commands.json` | the commands we sent |
| `*/measurements.json` | the measured solids, or why the program refused |
| `*/picture.png` | the picture on the page |

## Add an example

Put the model file in a folder of `examples/`. `solid/` has the same folders as `api/`:
choose the folder of the function that the example shows. A model that uses everything
together goes in `complete/`.

The docstring has the title, and names the API definitions that the model uses:

```python
"""A plate with two holes.

---
api: [API-BOX, API-CYLINDER, API-CUT, API-MOVE]
"""
```

`check.py library structure` loads the model and compares this list with the functions
that really run. Add the calculated volume to `features/forge/build.feature`. The page
groups the examples by folder and links to each API definition.

The tools behind `check.py`, and what runs on GitHub, have their own page:
[tools/README.md](tools/README.md). The library never uses them;
[the three parts of this repository](tools/docs/repository.md) says what belongs where.

## Add a function

1. Describe the function in `api/`: parameters, units, limits and an example.
   Choose the folder with [the layout](docs/architecture/api.md#the-layout-of-api).
2. Write the rule and its scenarios in the same place in `features/`. Calculate the expected value by
   hand; never copy it from the output.
3. Unsure what a CAD program does? Write a probe first.
4. Write the code and refer to the API definition in the docstring.
5. Write in `docs/design/` what each CAD program does itself and what CBF chose, and name that choice
   in the field `design` of the API definition. Then run `python -m tools.trace`, which writes the
   index of the probes again.
6. Is there a choice about CBF that someone must know later? Give it a page in
   `docs/architecture/`, and a link in `docs/architecture.md`. A choice about how we work
   gets one in `tools/docs/`.

## Write it in the changelog

[CHANGELOG.md](CHANGELOG.md) is for people who write models. A pull request that they notice
adds its own entry: a new function, another result, a new error, or a mistake that is solved.
Work on tests, tools or the inside of CBF gets no entry.

- Put the entry under *Unreleased*, at the top of the subject that it is about. Is there no
  subject that fits? Add one. Pull requests about different subjects then do not get in
  each other's way.
- Say in one or two sentences what someone can do now, with the number of the pull request. The
  guide and the API definition explain the rest.
- Can an existing model break, or get another shape? Then put it under *Change your model*, with
  what to write instead.
- Does it change something that is not released yet? Correct the old entry as well, so that the
  list says what CBF does now.

**A new version.** The version in `pyproject.toml` stays `0.1.0.dev0` until we release 0.1.0; a
pull request does not change it. For a release, one pull request changes the version to `0.1.0`,
and *Unreleased* to `0.1.0` with the date. The merged commit gets the tag `v0.1.0`. After that the
version becomes `0.2.0.dev0`, with a new, empty *Unreleased* above the old one.

## Refer to something

| Kind | Example | Where it is written |
| --- | --- | --- |
| API definition | `API-CUT` | a file in `api/` |
| Rule | `CUT-01` | a `Rule:` in `features/`, as its tag |
| Key point | `ARCH-CUT-01` | the YAML header of a page in `docs/architecture/` |
| Design choice | `DESIGN-COMBINE-01` | a heading of a page in `docs/design/` |
| Probe | `PROBE-CUT-01` | the YAML header of a file in `probes/` |

Every Python file starts with a text that says what it is for. Below it, a header refers to
the key point, rule or API definition that explains why the file is as it is. Only refer to
something that really is about the file; if nothing fits, a key point may be missing.
`check.py library trace` refuses a file without this.

A class or function refers to them in the same way, at the end of its docstring:

```python
"""Remove the material of other from this shape.

---
api: [API-CUT]
architecture: [ARCH-CUT-01]
probes: [PROBE-CUT-01]
"""
```

A public function refers to its API definition, and that names the rules. Other code can
refer to a rule directly, with `rules: [LOAD-02]`.

`python check.py library trace` checks every reference and writes
`build/library/trace.html`, where
you can click from a key point to its code, rules, tests, probes and last results.
