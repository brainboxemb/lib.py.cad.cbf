---
id: ARCH-CHECK-01
title: One command checks one side or one part, and says little
status: accepted
proven_by: [tools/tests/unit/test_check.py]
---

# One command checks one side or one part, and says little

**Problem.** When every change runs everything, checking is slow, and long output hides
what matters. Reading that output also costs an AI assistant tokens.

**Choice.** `check.py` runs the library, the runner, the tools, or one part of them. A good part
prints one line. A bad part prints the scenario, what we expected and what we got. The
full output goes to `build/`. GitHub starts the same command.
