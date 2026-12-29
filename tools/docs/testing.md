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
last two. The [runner](../../runner/docs/batch.md) has only unit tests, in
`runner/tests/`.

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

## Features and steps

We use [behave](https://behave.readthedocs.io). A `.feature` file has the rules and
scenarios as text. It has the same place as the
[API definition](../../docs/architecture/api.md#the-layout-of-api) of the function.
`check.py library trace` refuses a rule in another place than an API definition that
refers to it. A function without rules of its own, such as `Axis`, has no feature file and
refers to the rule of another function.

The Python code behind the sentences is in `features/steps/`. Behave wants that folder
there. A sentence belongs to all features, so the files follow the kind of step:

| File | Steps that |
| --- | --- |
| `model_steps.py` | write or load a model, and look at the model tree |
| `command_steps.py` | look at the commands for a CAD program |
| `measure_steps.py` | judge the solid that a CAD program made |
| `save_steps.py` | save a design or a picture, and read it again |
| `warning_steps.py` | look at the warnings of a build |
| `batches.py` | no steps; [collects all models and builds them in one session](../../runner/docs/batch.md) |
| `expect.py` | no steps; the comparisons they share |

## Every test file says what it is for

The docstring of a test file starts with its purpose. Below the line it refers to the
rules, API or key points it protects:

```python
"""The planner gives every basic shape its final position.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01]
"""
```

## Every test says what it tests and what it expects

```python
def test_moves_add_up():
    """Test: a box that is moved twice, by x=5 and by x=1, z=2.
    Expect: one position, (6, 0, 2), and no separate moves.
    """
```

- **Test** is the situation or the input, **Expect** the result that must come out.
- Be concrete: write the value or the error, not "it works" or the name again.
- One docstring covers all cases of a parametrized test.
- A scenario in `features/` needs no extra text, because Given and Then say the same.

## What the check does

`check.py library trace` refuses a test file without a purpose, without a reference or
outside these folders, and a test without Test and Expect. It cannot see whether the
text is true, so read it when you review a test. All texts are listed in
`build/library/trace.html`, so you never need to keep a list by hand.
