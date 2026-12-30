---
id: ARCH-VERSION-01
title: Every merge has its own version, and Git counts it
status: accepted
proven_by: [tools/tests/integration/test_version.py]
---

# Every merge has its own version, and Git counts it

**Problem.** The version was always `0.1.0.dev0`. So nobody could tell which CBF was tested, or
what was added since the last test.

**Choice.** A tag such as `v0.1.0` is a release. Git counts the merges after it, and nobody writes
a version in a file:

| Version | What it is |
| --- | --- |
| `0.1.0` | the release with the tag `v0.1.0` |
| `0.2.0.dev3+g1a2b3c4` | a *snapshot*: the third merge after 0.1.0, on the way to 0.2.0, with its commit |

`python -m cbf --version` shows it. An archive of a commit that you download from GitHub has the
version too, so a project that uses one fixed commit of CBF also knows it.

**Not chosen.** A number that each pull request raises gives a conflict between every two open pull
requests. A release for every merge gives a long list in which nothing stands out.

**Limits.**

- The number comes when CBF is installed. After `git pull` in an editable installation, install it
  again.
- Without the tags, as in a clone with only the last commit, the number is not right. The commit
  behind it still is.
- An archive has the version only when the commit is newer than this page.
