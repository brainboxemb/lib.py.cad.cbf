# How we test

Every kind of test answers one question. Choose the first kind that can answer yours.

| Kind | Question | Where | CAD program |
| --- | --- | --- | --- |
| Unit | Does one layer do its work? | `tests/unit/` | no |
| Integration | Do the layers work together, up to the commands? | `tests/integration/` | no |
| Structure | Does the code keep the promises of the architecture? | `tests/structure/` | no |
| Rules | Does a model behave as we specified? | `features/`, scenarios without `@cad` | no |
| Measurements | Does the CAD program make the solid we calculated? | `features/`, scenarios with `@cad` | yes |
| Open program | Can CBF build in a program that the user opened? | `features/`, one scenario with `@open` | yes, with its window |
| Probes | How does the CAD program itself behave? | `probes/` | yes |

The tools have the same kinds in `tools/tests/` and `tools/features/`, without the
last three. The [runner](../../runner/docs/batch.md) has only unit tests, in
`runner/tests/`.

Rules and measurements share a file on purpose. A rule has one place, and below it you
see both the commands we expect and the solid that must come out. They run separately:
`check.py library rules` and `check.py library measure --cad all`.

A pull request builds only the models for which CBF sends something new, and `main` builds
all of them after the merge; see [the memory](../../runner/docs/memory.md). A scenario with
`@full` starts its own programs and is slow, so it only runs in a full check. Use that tag
only when a small scenario checks the same thing in every pull request.

## What goes where

- **Unit:** give one layer its input and look at its output. Do not go through a CAD
  translator to test a shape.
- **Integration:** use a model file or the real chain. Replace only the CAD program,
  with a stub.
- **Rules:** write what a model author would notice. Something only a developer sees
  is a unit test.
- Do not test the same thing twice. When a rule covers it, a unit test is only useful
  for a detail that the rule cannot show.

## A new version of a CAD program

There are two questions about a CAD program, and each has its own test.

| | Normal development | An open program |
| --- | --- | --- |
| Question | Does CBF make the right solid? | Can CBF work in the window of the user? |
| Test | all measurements | one small model per program |
| The program | starts by itself, without a window | you open it yourself |
| When | every pull request, and all of them on `main` | a new version of the program, or before a release of CBF |
| Command | `check.py library measure --cad all` | `check.py library open --cad all` |

The remote tool needs the second one. That test opens a new design, builds in it, measures,
and checks that a second build in the same design is refused. It does not repeat the
measurements: what CBF sends is the same with and without a window.

To run it, open SolidCraft and MitCAD, answer any dialog, and give the command. Choose one
program with `--cad mitcad`. SolidCraft must allow it in Preferences > Assistant > Agents
through MCP. The new designs stay open; close them without saving.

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
| `message_steps.py` | read along with the commands |
| `session_steps.py` | build in a program that is already open |
| `units_steps.py` | build a model in another unit |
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

## Every test explains what it does

A test always has a written explanation, as long as it takes to understand the test without
reading the code. Someone who changes it later must be able to see what it is meant to
check. The fields below it are YAML.

```python
def test_moves_add_up():
    """Checks that moves after each other are calculated together, so that the CAD
    program gets the shape at its final place.

    ---
    given: a box that is moved twice, by x=5 and by x=1, z=2.
    expect: one position, (6, 0, 2), and no separate moves.
    """
```

A scenario has the explanation as `description`. `Given` and `Then` already say the rest. The
YAML stands in comments, because behave would read a line of plain text that starts with
"and" as a step.

```gherkin
Scenario: Cut beside the solid
  # ---
  # description: >-
  #   Checks that a cut that does not touch the solid changes nothing and is no error.
  # notes: >-
  #   MitCAD refuses a shape that cuts directly and misses, so we use a separate combine
  #   there.
  # probes: [PROBE-CUT-02]
  # ---
  Given the model Box(10, 10, 10) - Box(5, 5, 5).move(x=50)
```

| Field | What it says | When |
| --- | --- | --- |
| the explanation, or `description` | what the test does and what it checks | always |
| `given`, `expect` | the situation, and the result that must come out | always in a Python test |
| `notes` | reasons or knowledge that you need and cannot see in the test | only when there is something to say |
| `probes`, `architecture`, `rules`, `api` | where that knowledge comes from | with `notes`, if it is written down somewhere |

**When to write `notes`.** Think of someone who wants to remove or change the test. Would they
miss something? For example: a CAD program that behaves in an unexpected way, a case that
looks like a double but is not, or a number that is hard to understand. If you do not know
the reason, do not make one up. A `Rule:` can have `notes` too, for all its scenarios.

- Be concrete: write the value or the error, not "it works" or the name again.
- Explain what the test checks; do not only repeat its name.
- One docstring covers all cases of a parametrized test.

## What the check does

`check.py library trace` refuses a test file without a purpose, without a reference or
outside these folders, and a test or a scenario without its explanation or a required
field. It never asks for `notes`. It cannot see whether a text is true or useful, so read it
when you review a test. All texts are listed in `build/library/trace.html`, so you never
need to keep a list by hand.
