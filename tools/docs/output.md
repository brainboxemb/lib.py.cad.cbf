---
id: ARCH-OUT-01
title: Making output and publishing it are separate, and both only on request
status: accepted
proven_by: [OUT-01, OUT-02, OUT-03, PUB-01, PUB-02]
---

# Making output and publishing it are separate, and both only on request

**Problem.** When every push builds, writes and publishes, it is hard to see what
produced a page, and one failure blocks everything. In CBPF the code for this grew
larger than we could maintain.

**Choice.** There are two tasks. They only share the output branches.

| Task | Reads | Writes |
| --- | --- | --- |
| `Output` | the examples of one pull request, or of `main` | `build/pr-X` or `build/main` |
| `Publish` | all `build/` branches | `gh-pages`: an overview, and a folder per branch |

- An output branch has no source code and exactly one commit. New output replaces it,
  so the repository does not grow.
- Delete the branch `build/pr-X` to remove its page; the next publish leaves it out.
- Only the last step of each task may write to the repository. In `Output` that step
  does not run code from the pull request.

**The code.** The tasks are in `tools/output/tasks.py` and get their files through
`Branches`. The rules are tested with branches in memory. Only `GitBranches` knows Git,
and its tests use a repository in a temporary folder. The workflows start these tasks
and contain no logic of their own.
