---
id: ARCH-TRACE-01
title: References are checked, and the overview is made from the sources
status: accepted
proven_by: [tools/tests/unit/test_trace.py]
---

# References are checked, and the overview is made from the sources

**Problem.** A list of tests or functions that someone keeps by hand is soon wrong.

**Choice.** Every key point, API definition, rule, example, test file and probe describes itself
in a small YAML header. `tools/trace` reads those, reports what does not fit, and makes
the overview. There is no second list.

The overview of the key points is `docs/architecture.md` for the library and
`tools/README.md` for the tools.

| Kind | Must have |
| --- | --- |
| Key point | proof, code or a test that uses it, and a link in the overview |
| API definition | a rule, and code that refers to it |
| Rule | a scenario, and code or an API definition that uses it |
| Example | a title, the API definitions it uses, and a folder for its category |
| Python file | a text that says what it is for, and a reference in its header |
| Test file | a purpose, a reference, and a folder for its kind |
| Test | an explanation of what it does, `given` and `expect` |
| Scenario | an explanation of what it does, as `description` |
| Probe | a key point or code that uses it |

A file that only passes on names of other files, as most `__init__.py` files do, needs no
header. The text is enough.
