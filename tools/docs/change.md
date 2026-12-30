---
id: ARCH-CHANGE-01
title: A pull request names an agreed change, or says why it needs none
status: accepted
proven_by: [tools/tests/unit/test_change.py, tools/tests/structure/test_limits.py]
---

# A pull request names an agreed change, or says why it needs none

**Problem.** There was a rule to start with an issue, but nothing checked it. Twelve pull requests in a row had none.
And a limit that was only written in a design document was found again by the first model that needed it.

**Choice.** The workflow `Change` reads the description of a pull request. One of these must be in it:

| You write | What must be there |
| --- | --- |
| `Closes #57`, or `Fixes` or `Resolves` | a file `docs/changes/57-*.md` |
| `Part of #57` | the same file; the issue stays open |
| `No issue: only a typing mistake` | a reason of at least two words |

- It looks for the file, and does not ask GitHub about the issue. So it also works without a network.
- It cannot know whether the owner agreed, or whether a reason is a good one. A person reads that.
- It skips comments and code, so a description can explain the rule.
- It runs again when you change the description.

A test also checks that every *Later* in `docs/design/` has an issue, and that the issue is in
[what CBF cannot do](../../docs/guide/limits.md).

**Not chosen**

- *A list of files for which an issue is needed.* A small change in `src/` can need none, and a page can need one.
- *A template for pull requests.* It is filled in without reading, and a pull request through the API skips it.
