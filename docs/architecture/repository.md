---
id: ARCH-REPO-01
title: The library works without the tools of the repository
status: accepted
proven_by: [tests/structure/test_separation.py]
---

# The library works without the tools of the repository

**Problem.** When tests of the library and tests of the build code are mixed, it is
unclear what a failure means, and neither can change alone.

**Choice.** The library and `tools/` each have their own code, tests, rules and
documents. The tools may use the library; the library and its tests never use the
tools.
