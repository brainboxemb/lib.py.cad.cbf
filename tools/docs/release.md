---
id: ARCH-RELEASE-01
title: A new version in the changelog is a release
status: accepted
proven_by: [tools/tests/unit/test_release.py, tools/tests/structure/test_workflows.py]
---

# A new version in the changelog is a release

**Problem.** A release is a tag, a text and a page on GitHub. Made by hand, they can differ from
the changelog or belong to a commit that nobody checked.

**Choice.** A release is an ordinary pull request. It gives *Unreleased* in `CHANGELOG.md` a number
and a date. After the merge:

1. `Library` builds and measures everything on `main`.
2. When that is good, `Release` sees that the newest version has no tag. It makes the tag, such as
   `v0.2.0`, and a release with that part of the changelog.

After any other merge `Release` finds the tag, and does nothing. So the owner decides about a release
by merging, and nobody has to do something afterwards.

- `Release` runs only code of `main`, and only after a merge.
- When `Library` fails, there is no release. Run it again, or merge a repair; the release then
  follows by itself.
- A title in the changelog that is written in another way fails the check of the pull request.

**Limit.** After a repair, the release is of the commit with the repair, and has everything that was
merged before it.

`python -m tools.release` shows what would be released.
