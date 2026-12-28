---
id: ARCH-EDGE-01
title: An edge is identified by the two faces that meet there
status: proposed
proven_by: [PROBE-EDGE-01]
---

# An edge is identified by the two faces that meet there

This page is a proposal. No code uses it yet.

**Problem.** A fillet or a chamfer needs an edge that stays the same edge when the
model changes. An index or a point does not survive a change. In CBPF this
knowledge was hidden in the code.

**What the programs do.** Both name an edge after the two faces that meet:
`F1:+x|F1:+z` in SolidCraft and `E{F1:side0|F1:top}` in MitCAD.

**What goes wrong.** A face name holds the number of the feature. When two holes
change places in the model, the names stay the same but point at the other hole.
So we cannot store these names in a model.

**Direction.** The IR names a face by the shape that made it and its side, for
example "the top of this box". An edge is a pair of such faces. The backend looks
up the names of the CAD program at the moment it builds the model.
