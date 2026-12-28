# How to develop

## Set up

```sh
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev,solidcraft]'
```

On Windows the program is `.venv\Scripts\python`. This is enough for all tests
that need no CAD program.

SolidCraft: its Python library downloads the matching program the first time.
MitCAD: install version 0.86.0 and put `mitcad-cli` on the PATH, or set
`CBF_MITCAD_CLI` to its path.

## Check your work

```sh
python check.py                       # style, unit tests, rules, references
python check.py unit                  # one part: style, unit, rules, trace
python check.py rule CUT-01           # one rule and its scenarios
python check.py --cad solidcraft      # rules measured in one CAD program
python check.py --cad all             # rules measured in both
python check.py rule CUT-01 --cad all
python check.py probe EDGE --cad all  # probes with EDGE in their id
python check.py examples --cad all    # build and draw the examples
python check.py examples plate --cad mitcad  # examples with plate in their name
```

A good run prints one line per part. A bad run prints the scenario, what we
expected and what we got. The full output is in `build/logs`.

`examples` writes `build/examples.html`: every example with its code, the pictures
and measured values of both CAD programs, and the commands we sent. It fails when the
programs do not agree. Put a new example in `examples/`, and add its calculated volume
to `features/examples.feature`.

## What GitHub runs

| Workflow | When | What |
| --- | --- | --- |
| `Check` | every pull request, `main`, or by hand | tests without CAD, and the measurements |
| `Output` | only by hand | builds examples and writes them to `build/pr-X` |
| `Publish` | only by hand | puts all `build/` branches on GitHub Pages |

To show the output of a pull request, start `Output` under Actions with the number of
the pull request, and if you like a part of an example name. Then start `Publish`.
[Why these are separate](architecture/output.md).

The CAD programs run in the Docker images `cad-solidcraft` and `cad-mitcad`. The
workflows only start commands that also work on your own computer:

```sh
python check.py examples --cad all
python -m tools.output make 12     # make build/output for pull request 12
python -m tools.output write 12    # pushes to build/pr-12
python -m tools.output publish     # pushes to gh-pages
```

## Add a function

1. Write the rule and its scenarios in `features/`. Calculate the expected value by
   hand; never copy it from the output.
2. Unsure what a CAD program does? Write a probe first.
3. Write the code and refer to the rule in the docstring.
4. Is there a choice that someone must know later? Give it a page in
   `docs/architecture/`.

## Refer to a rule, key point or probe

| Kind | Example | Where it is written |
| --- | --- | --- |
| Rule | `CUT-01` | a `Rule:` in `features/`, as its tag |
| Key point | `ARCH-CUT-01` | the YAML header of a page in `docs/architecture/` |
| Probe | `PROBE-CUT-01` | the YAML header of a file in `probes/` |

Code refers to them at the end of a docstring:

```python
"""Remove the material of other from this shape.

---
rules: [CUT-01]
architecture: [ARCH-CUT-01]
probes: [PROBE-CUT-01]
"""
```

`python check.py trace` checks every reference and writes `build/trace.html`, where
you can click from a key point to its code, rules, probes and last results.
