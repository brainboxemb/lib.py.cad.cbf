"""A hook with two screw holes and a window; the CBPF catalog has it as wall_hook.

---
api:
  - API-ANCHOR
  - API-AT
  - API-AXIS
  - API-CHAMFER
  - API-CONE
  - API-CUT
  - API-CYLINDER
  - API-EDGES-ALONG
  - API-EDGES-AROUND
  - API-EXTRUDE
  - API-FILLET
  - API-JOIN
  - API-MOVE
  - API-OUTLINE
  - API-OUTLINE-CLOSE
  - API-OUTLINE-DOWN
  - API-OUTLINE-LEFT
  - API-OUTLINE-LINE-TO
  - API-OUTLINE-RIGHT
  - API-OUTLINE-UP
  - API-PLANE
  - API-SKETCH
"""

from math import sqrt

from cbf import Anchor, Axis, Cone, Cylinder, Edges, Outline, Plane, Sketch

height, thickness, rib = 57, 15, 6
bar = height - 25  # the height of the top of the bar
diagonal = rib * sqrt(2)  # the slope is as thick as a rib

with Sketch(Plane.XZ) as front:
    (
        Outline(0, 0)
        .right(rib)
        .line_to(32, 26)
        .up(16)
        .left(rib)
        .down(10)
        .left(20)
        .up(25)
        .left(rib)
        .close()
    )

with Sketch(Plane.XZ) as triangle:
    (
        Outline(rib, diagonal)
        .line_to(bar - diagonal, bar - rib, radius=2)
        .line_to(rib, bar - rib, radius=2)
        .close(radius=2)
    )

hook = front.extrude(thickness, centered=True)
hook = hook.fillet(2, Edges.along(hook))
window = triangle.extrude(thickness, centered=True)
access = Cylinder(d=8, h=26, axis=Axis.X, anchor=Anchor.LEFT).at(x=rib, z=17)

model = hook - window - access
model = model.chamfer(1.5, Edges.around(hook.top), Edges.around(hook.bottom))

screw = Cylinder(d=4.2, h=rib, axis=Axis.X, anchor=Anchor.LEFT)
sink = Cone(d=4.2, top_d=6.2, h=1, axis=Axis.X, anchor=Anchor.LEFT)
relief = Cone(d=4.8, top_d=4.2, h=0.3, axis=Axis.X, anchor=Anchor.LEFT)
for z in (17, 47):
    model -= screw.move(z=z) + sink.move(x=rib - 1, z=z) + relief.move(z=z)
