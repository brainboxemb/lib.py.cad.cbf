---
id: ARCH-OUT-01
title: Making output and publishing it are separate, and both only on request
status: accepted
proven_by: [OUT-01, OUT-02, OUT-03, OUT-04, PUB-01, PUB-02]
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

- The branch has the page and a folder for every example, with the files that
  [the examples check](../../CONTRIBUTING.md#check-your-work) makes. Only those files are
  copied, so logs and backups never get there.
- An output branch has no source code and exactly one commit. New output replaces it,
  so the repository does not grow.
- Delete the branch `build/pr-X` to remove its page; the next publish leaves it out.
- Only the last job of each task may write to the repository. In `Output` that job does
  not run code from the pull request. It reads its files to make the page, and refuses
  symbolic links, because a link could put another file on the page.
- `Output` uses three runners: one for each CAD program, because each has its own image,
  and one that makes the page and writes the branch. Starting a runner costs more time
  than its work, so a separate job for the page is not worth it.
- So the page is made by the code of the branch that you start from. Start from the
  branch of the pull request when it changes the page itself.

## When the programs do not agree

The example fails, on the page too. Sometimes a difference is
right: for `Thread("M6")` each program chooses its own bore. Then the header of the example gives the
difference in volume in mm3, and the reason. The page shows that reason.

```yaml
differs:
  volume: 13.814778
  reason: The model asks for M6, and each program chooses the bore for it.
```

Only that difference is accepted. With another volume, another size or no difference at all, the example
still fails.

## The code

The tasks are in `tools/output/tasks.py` and get their files through
`Branches`. The rules are tested with branches in memory. Only `GitBranches` knows Git,
and its tests use a repository in a temporary folder. The workflows start these tasks
and contain no logic of their own.
