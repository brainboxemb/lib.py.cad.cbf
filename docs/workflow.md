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
```

A good run prints one line per part. A bad run prints the scenario, what we
expected and what we got. The full output is in `build/logs`.

`examples` writes `build/examples.html`: every example with its code, the pictures
and measured values of both CAD programs, and the commands we sent. It fails when the
programs do not agree. Put a new example in `examples/`, and add its calculated volume
to `features/examples.feature`.

## What GitHub runs

| When | What |
| --- | --- |
| Every pull request | `Check`: tests without CAD, and the measurements in both programs |
| After a merge to `main` | `Check`, and `Examples`: the examples page, published on GitHub Pages |
| By hand, under Actions | one part of `Check`, or `Examples` |
| A pull request that changes the examples page | `Examples`, without publishing |

The page of a run is under Artifacts as `examples.html`; it opens in the browser. The
CAD programs run in the Docker images `cad-solidcraft` and `cad-mitcad`. A workflow
only calls `check.py`, so everything can be repeated on your own computer.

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
