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
```

A good run prints one line per part. A bad run prints the scenario, what we
expected and what we got. The full output is in `build/logs`.

GitHub runs `check.py` and the measurements for every pull request, in the
Docker images `cad-solidcraft` and `cad-mitcad`. You can also start one part by hand
under Actions.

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
