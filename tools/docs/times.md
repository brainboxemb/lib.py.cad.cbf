---
id: ARCH-TIME-01
title: Every check keeps its times, and every run on GitHub shows them
status: accepted
proven_by: [tools/tests/unit/test_times.py]
---

# Every check keeps its times, and every run on GitHub shows them

**Problem.** A check becomes slower a little at a time. Without numbers we only notice it when
it is slow, and then have to find out why.

**Choice.** `check.py` always writes down how long each part took, and how long each model took
to build. `python -m tools.times library` makes a report of the last check. On GitHub the same
report stands on the page of the run, with the steps of the job, such as getting the image of
the CAD program.

The report shows the slowest models with their scenario, at most ten, and how many models were
[the same as before](../../CONTRIBUTING.md#check-your-work). The times of the models together
are longer than the check itself, because several are built at the same time.

There is no limit that makes a check fail, because the machines of GitHub differ too much.
