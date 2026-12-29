---
id: ARCH-MEMORY-01
title: Build a model again only when CBF sends something else
status: accepted
proven_by: [runner/tests/unit/test_together.py]
---

# Build a model again only when CBF sends something else

**Problem.** Every pull request built all models in both CAD programs, also those that it did
not change. That took longer with every function we added. How the programs behave is
already known from the probes and from the last time.

**Choice.** We keep every message that CBF sent for a model, with the answer of the program.
The next time CBF does all its work again, but gets the answers from this memory.

| What CBF sends | What happens |
| --- | --- |
| exactly the same messages | the program would make the same solid, so we use its old answers |
| anything else, or a new model | the model is built in the program |

The scenarios judge both in the same way. So a change in how CBF reads an answer, or in what
a scenario expects, is always noticed.

**Why messages, and not the files that changed.** Nearly every new function changes a file
that all models use. Then everything would be built again. The messages show which models
really differ.

**Always built.** A model that is refused, and one with a picture or a saved file.

**When all is built.** Only `check.py library measure --new` uses the memory. Without `--new`
every model is built, and the memory starts again. On GitHub a pull request uses `--new`, and
`main` builds everything after the merge.

**Limit.** The memory is only right for one version of a CAD program. GitHub starts a new one
when the version changes. On your own computer, measure once without `--new` after you
install another version.
