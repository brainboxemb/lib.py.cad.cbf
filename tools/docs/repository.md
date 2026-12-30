---
id: ARCH-REPO-01
title: The library, the runner and the tools are three separate parts
status: accepted
proven_by: [tools/tests/structure/test_separation.py]
---

# The library, the runner and the tools are three separate parts

**Problem.** When the library, the way we test it and the code for GitHub are mixed, it is
unclear what a failure means, and none of them can change alone. A model author also gets
code and pages that are not for them.

**Choice.** Each part has its own code, tests and documents.

| Part | What it is for | May use |
| --- | --- | --- |
| library: `src/`, `api/`, `docs/`, `features/`, `tests/`, `probes/`, `examples/` | describe and build a model | only itself; the measurements in `features/` also use the runner |
| `runner/` | build many models in one session of a CAD program | the library |
| `tools/` | check, make output and publish | the library and the runner |

Only `src/cbf` goes into the package that a model author installs.

**Where a page belongs.** Ask what it explains.

| It explains | Place |
| --- | --- |
| how you write a model | `docs/guide/` |
| how CBF works | `docs/architecture/`, with a link in `docs/architecture.md` |
| how many models are built in one session | `runner/docs/` |
| how we test, check and publish | `tools/docs/` |
| what you do to change CBF | `CONTRIBUTING.md` |
| what we agreed to change, in any of the three parts | `docs/changes/` |
