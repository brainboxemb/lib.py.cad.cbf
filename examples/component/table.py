"""A table with a top and four times the same leg.

---
api:
  - API-ANCHOR
  - API-AT
  - API-AXIS
  - API-BOX
  - API-COMPONENT
  - API-COMPONENT-AT
  - API-COMPONENT-COPY
  - API-CYLINDER
  - API-EDGES-ALONG
  - API-FILLET
"""

from cbf import Anchor, Axis, Box, Component, Cylinder, Edges

with Component("Table") as table:
    with Component("Top"):
        top = Box(800, 400, 20, anchor=Anchor.BOTTOM).at(z=400)
        top.fillet(30, Edges.along(Axis.Z))

    with Component("Leg") as leg:
        Cylinder(d=40, h=400, anchor=Anchor.BOTTOM)
    leg.at(x=-350, y=-150)
    leg.copy().at(x=350, y=-150)
    leg.copy().at(x=-350, y=150)
    leg.copy().at(x=350, y=150)

model = table
