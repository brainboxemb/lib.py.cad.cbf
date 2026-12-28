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
describe what CBF has.

- The docstring of the function has the same summary and refers to the file.
- `tests/structure/test_api.py` compares names, order, types and default values with
  the real code. A public function without a file fails, and so does a file without a
  function.
- Every example runs in the tests, for both CAD programs, without starting them.

## One layout for api and features

`api/` and `features/` have the same folders. `api/solid/shapes/box.yml` says how you
call a box, and `features/solid/shapes/box.feature` says how a box behaves.

| Folder | What belongs there |
| --- | --- |
| `solid/shapes/` | basic 3D shapes |
| `solid/operations/` | make a new solid from other solids |
| `solid/placement/` | move and turn solids |
| `sketch/` | the same three folders for 2D, when the first 2D function comes |
| `forge/` | load, build and measure a model |

`check.py library trace` refuses a rule in another place than an API definition that
refers to it. A function without rules of its own, such as `Axis`, has no feature file
and refers to the rule of another function.

**What does not belong here.** How a function behaves is a rule in `features/`. Why it
was built this way is a key point in `docs/architecture/`.
