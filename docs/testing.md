# How we test

Every kind of test answers one question. Choose the first kind that can answer yours.

| Kind | Question | Where | CAD program |
| --- | --- | --- | --- |
| Unit | Does one layer do its work? | `tests/unit/` | no |
| Integration | Do the layers work together, up to the commands? | `tests/integration/` | no |
| Structure | Does the code keep the promises of the architecture? | `tests/structure/` | no |
| Rules | Does a model behave as we specified? | `features/`, scenarios without `@cad` | no |
| Measurements | Does the CAD program make the solid we calculated? | `features/`, scenarios with `@cad` | yes |
| Probes | How does the CAD program itself behave? | `probes/` | yes |

The tools have the same kinds in `tools/tests/` and `tools/features/`, without the
last two.

Rules and measurements share a file on purpose. A rule has one place, and below it you
see both the commands we expect and the solid that must come out. They run separately:
`check.py library rules` and `check.py library measure --cad all`.

## What goes where

- **Unit:** give one layer its input and look at its output. Do not go through a CAD
  translator to test a shape.
- **Integration:** use a model file or the real chain. Replace only the CAD program,
  with a stub.
- **Rules:** write what a model author would notice. Something only a developer sees
  is a unit test.
- Do not test the same thing twice. When a rule covers it, a unit test is only useful
  for a detail that the rule cannot show.

## Every test file says what it is for

The docstring of a test file starts with its purpose. Below the line it refers to the
rules, API or key points it protects:

```python
"""The planner gives every basic shape its final position.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01]
"""
```

The name of a test is a sentence that says what must be true. `check.py library trace`
refuses a test file without a purpose, without a reference, or outside these folders.
It lists every test file with its sentences in `build/library/trace.html`, so you
never need to keep a list by hand.
