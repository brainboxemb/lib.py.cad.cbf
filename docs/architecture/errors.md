---
id: ARCH-ERROR-01
title: A mistake is refused as early as possible, with the line in the model file
status: accepted
proven_by: [BOX-02, LOAD-02, SAVE-02, BUILD-05, tests/integration/test_translate.py, tests/integration/test_forge.py]
---

# A mistake is refused as early as possible, with the line in the model file

**Problem.** A CAD program refuses a wrong size late, and in its own words. The author then
has to find out which line of the model caused it.

**Choice.** Every error is a `CbfError`, and its kind says where to look.

| Error | What is wrong | When |
| --- | --- | --- |
| `InvalidModelError` | the model itself, such as a negative size | while the model file runs, or in the plan |
| `NotSupportedError` | the chosen program cannot make this | as early as that is known, and at the latest during the build |
| `BackendError` | the program refused a command, or did not start | during the build |

- Every number is checked when it enters the tree, in `ir/values.py`. So no other code has
  to check sizes again.
- While a model file runs, `Forge` adds the line that led to the mistake.
- Every shape and every operation keeps its own line (`Source`), because its problem can show
  later. A command for the CAD program knows that line, so also a refusal of the program
  names it.
- When two readings are possible, CBF gives an error instead of a guess.

Something that may be what the author wants gives a warning instead, such as
[loose pieces](pieces.md).
