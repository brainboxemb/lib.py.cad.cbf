---
id: ARCH-API-01
title: The API is defined in YAML, and the code must match it
status: accepted
proven_by: [tests/structure/test_api.py, tests/integration/test_translate.py]
---

# The API is defined in YAML, and the code must match it

**Problem.** In CBPF the definition of the API became large and hard to compare with
the code. In code alone, units, limits and examples have no fixed place.

**Choice.** `api/` has one small file for every function a model author can use, with
its parameters, units, limits, an example and the rules that specify it. We only
describe what CBF has. `unit: length` means the unit that you choose on the backend.

- The docstring of the function has the same summary and refers to the file.
- `tests/structure/test_api.py` compares names, order, types and default values with
  the real code. A public function without a file fails, and so does a file without a
  function.
- Every example runs in the tests, for both CAD programs, without starting them.

## The layout of api

| Folder | What belongs there |
| --- | --- |
| `solid/shapes/` | basic 3D shapes |
| `solid/operations/` | only what you call on a solid, to make a new one |
| `solid/operations/hole_params/` | what you give to `hole`, such as `Thread` |
| `solid/steps/` | steps that you define first, such as `Hole`, and add with `+` |
| `solid/edges/` | choose edges of a solid |
| `solid/placement/` | move and turn solids |
| `component/` | parts with a name, and where they are |
| `geometry/` | helpers that are no shape, such as `Axis`, `Anchor` and the layouts of a pattern; for solids and sketches |
| `parameter/` | parameters, and calculating with them |
| `sketch/` | the same folders for 2D |
| `sketch/outline/` | the segments of a free outline |
| `forge/` | load, build and measure a model |
| `forge/results/` | what you get back from `forge/` |

`operations/` has only what you call on a shape or a component. What you only give to one operation is in
a folder beside it, such as `hole_params/` beside `hole.yml`. What several functions use is in `geometry/`.

[The page with the whole API](../../api/README.md) says for every option which functions take it.
`python -m tools.trace` writes that page from the definitions.

`features/` has the same folders: `api/solid/shapes/box.yml` says how you call a box, and
`features/solid/shapes/box.feature` says how a box behaves.

## Solid and sketch

A *solid* is a 3D shape, and in the code the class `Solid`. A *sketch* is a drawing on a plane,
and what you draw on it is a `Profile`. "Basic shape" is the general word for a box or a circle.

An operation exists for both under the same name and with the same meaning, but each has
its own API definition and rules:

- The parameters differ. A sketch has no z to move along and only one angle to rotate.
- The result stays of the same kind: a solid minus a solid is a solid.
- A solid and a 2D shape cannot be combined with `+`, `-` or `&`; that gives an error.

**What does not belong here.** How a function behaves is a rule in `features/`. Why it
was built this way is a key point in `docs/architecture/`. What each CAD program can do itself, and what
CBF chose for this function, is in [the detailed design](../design/README.md). The field `design`
names those choices.
