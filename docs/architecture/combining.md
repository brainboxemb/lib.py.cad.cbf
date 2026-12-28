---
id: ARCH-COMBINE-01
title: A joined shape is one body, and joined tools are used directly
status: accepted
proven_by:
  - PROBE-COMBINE-01
  - PROBE-COMBINE-02
  - PROBE-SPLIT-01
  - PROBE-SPLIT-02
  - JOIN-01
  - JOIN-02
  - INTER-01
  - CUT-04
---

# A joined shape is one body, and joined tools are used directly

**Problem.** The programs do not agree on what a body is. When two shapes do not
touch, MitCAD makes two bodies of their join and SolidCraft makes one. A next
command knows only one name, so it could miss a piece without an error.

**Choice.**

1. The result of a join is always one body, also when the shapes do not touch.
2. Both programs treat several tools as one shape. So the planner writes
   `a - (b + c)` as one cut with two tools, and `a & (b + c)` as one intersection with
   two tools. Holes in different places then need no join.
3. `a & b & c` stays two intersections. One command with two tools would keep what `a`
   shares with `b` *or* `c`.
4. A cut or an intersection can fall apart. When another operation follows, the backend
   asks the program which pieces there are and joins them to one body first.

**Why step 4 is needed.** Both programs accept `a - b + c` when `a - b` falls apart, but
they use only the piece that kept the name. There is no error, and the model is wrong
(PROBE-SPLIT-01 and -02). The translator cannot know this, because only the CAD program
knows how many pieces there are. So this one join is not in the translated commands; it
is added while building, and only when there are pieces.

**Limit.** When nothing at all is left of `a - b`, going on is refused.

**Difference that stays.** The *number* of bodies can differ when the last operation
leaves loose pieces of a joined or intersected shape. The material is the same.
