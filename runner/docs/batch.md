---
id: ARCH-BATCH-01
title: Collect first, then build every model once in one session
status: accepted
proven_by: [runner/tests/unit/test_batch.py]
---

# Collect first, then build every model once in one session

**Problem.** Every measured scenario started and stopped a CAD program. That took more
time than building the model, most of all on GitHub.

**Choice.** Three steps, each in its own place.

| Step | Where | What it does |
| --- | --- | --- |
| Collect | the caller: the steps of the features, or the examples | makes a list of `Job`: a model, and whether we want a picture or files |
| Run | `runner/batch.py` | starts one CAD program once, builds every different model once in an empty design, and returns a `Result` for each |
| Judge | the caller again | compares the results with what we expect |

- A model that fails keeps its problem in its own result, and the next model goes on. When
  the program does not answer after a failure, it is started again.
- The measurements and the examples build in the same way.

**Why this is safe.** The library promises that every build starts in an empty design, and
its probes `PROBE-CLEAR-01` and `-02` show that nothing of an earlier model is left.

**How the scenarios are collected.** Before the first measurement, the steps of all chosen
scenarios run once in a collecting mode. A step that measures then only says what it needs.
After the batch the scenarios run as usual and read the results.

**Why it is no part of the library.** Nobody needs it to write or build a model. The
library does not know the runner. The runner uses `Forge`, as every other program can.

**Several sessions at the same time.** `runner/together.py` divides the measurements over
three sessions, each in its own process. Every session takes the next model when it is ready,
so a slow model does not hold up the others. A short list gets fewer sessions, because
starting a program also takes time. The examples still use one session.

**What does not belong here.** A batch does not know GitHub, Woodpecker or another CI
engine. Machines, containers and permissions are the work of that engine; it starts one
command per CAD program. There are no dependencies between jobs.

**Develop it on its own.** `runner/tests/unit/test_batch.py` uses a CAD program that only pretends,
and covers a crash, a refused model, equal models and the order.

**Limit.** Equal models from different lines are built once, so a warning names the line of
the first one.
