---
id: ARCH-CUT-01
title: Everything that is cut from one shape is cut at once
status: accepted
proven_by: [PROBE-CUT-01, PROBE-CUT-02, CUT-02, CUT-03]
---

# Everything that is cut from one shape is cut at once

**Problem.** A cut can split a solid. The CAD program then keeps the name for one
piece and gives the other piece a new name. A second cut on the old name misses
the other piece, without any error. The model is wrong and nobody notices.

**Choice.** The planner changes `a - b - c` into one cut of `a` with the tools
`b` and `c`. The result is the same solid, and no cut follows a split.

**Differences between the programs.**

- SolidCraft cuts with a single basic shape in one command, and accepts a cut that
  misses.
- MitCAD refuses a direct cut that misses. So for MitCAD each tool is a separate
  body, followed by one combine.

**When something else follows.** After `a - b`, a join or an intersection can still
follow. [ARCH-COMBINE-01](combining.md) says how the pieces stay together then.

**The exceptions.** An extrude [through everything](through.md) is no body, so it is a cut of its own. A
[pattern](patterns.md) that is cut away is one cut and a pattern of that cut. The backend then looks up all pieces again, so
a later step does not miss one.
