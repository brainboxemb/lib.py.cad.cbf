"""The top of an MFT table: a grid of holes, with eight slots in place of some of them.

It has no threaded holes in the underside yet. The CBPF catalog has them, as simple_mft.

---
api:
  - API-ANCHOR
  - API-AT
  - API-AXIS
  - API-BOX
  - API-CHAMFER
  - API-CIRCLE
  - API-CIRCULAR
  - API-CUT
  - API-EDGES-ALONG
  - API-EDGES-BETWEEN
  - API-EXTRUDE
  - API-LINEAR
  - API-OUTLINE
  - API-OUTLINE-CLOSE
  - API-OUTLINE-LEFT
  - API-OUTLINE-LINE-BY
  - API-OUTLINE-RIGHT
  - API-OUTLINE-UP
  - API-PATTERN
  - API-PLANE
  - API-PROFILE-PATTERN
  - API-PROFILE-JOIN
  - API-RECTANGLE
  - API-RECTANGULAR
  - API-REVOLVE
  - API-ROTATE
  - API-SKETCH
"""

from math import sqrt

from cbf import (
    Anchor,
    Axis,
    Box,
    Circle,
    Circular,
    Edges,
    Linear,
    Outline,
    Plane,
    Rectangle,
    Rectangular,
    Sketch,
)

thickness, pitch = 18, 76
columns, rows = 9, 7
slot_length = 80  # between the middles of its round ends

board = Box(805, 555, thickness, anchor=Anchor.BOTTOM)
corners = Edges.along(board, Axis.Z)

# Half of a hole of 20 mm, with a chamfer of 1 mm at the top.
with Sketch(Plane.XZ) as half:
    Outline(0, -1).right(10).up(thickness).line_by(2, 2).left(12).close()
hole = half.revolve(Axis.Y)

for_slots = [
    (column, row)
    for column in range(columns)
    for row in range(rows)
    if abs(column - 4) == abs(row - 3) and row != 3
]
beside_middle = [(4, 2), (3, 3), (4, 3), (5, 3), (4, 4)]
grid = Rectangular(
    columns, rows, x=pitch, y=pitch, centered=True, skip=for_slots + beside_middle
)
holes = hole.pattern(grid)

# Two slots in a row on each diagonal, between the places of the holes.
with Sketch(Plane.XY) as outline:
    ends = Circle(d=24).pattern(Linear(2, x=slot_length, centered=True))
    Rectangle(slot_length, 24) + ends
first = pitch + slot_length / 2 / sqrt(2)
step = 2 * pitch - slot_length / sqrt(2)
slot = outline.extrude(thickness + 2).rotate(z=45).at(first, first, -1)
slots = slot.pattern(Linear(2, x=step, y=step)).pattern(Circular(4))

top = board.chamfer(30, corners) - holes - slots
model = top.chamfer(1, Edges.between(board.top, slots.side))
