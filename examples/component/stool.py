"""A stool with a wooden seat on three steel legs.

---
api:
  - API-ANCHOR
  - API-AT
  - API-COMPONENT
  - API-COMPONENT-AT
  - API-COMPONENT-COPY
  - API-CYLINDER
  - API-MATERIAL
  - API-MATERIALS
"""

from cbf import Anchor, Component, Cylinder, Material, Materials

OAK = Material("Oak", density=0.75)

with Component("Stool") as stool:
    with Component("Seat", color="#c8964b", material=OAK):
        Cylinder(d=300, h=30, anchor=Anchor.BOTTOM).at(z=420)

    with Component("Leg", color="#303840", material=Materials.STEEL) as leg:
        Cylinder(d=25, h=420, anchor=Anchor.BOTTOM)
    leg.at(x=110)
    leg.copy().at(x=-55, y=95)
    leg.copy().at(x=-55, y=-95)

model = stool
