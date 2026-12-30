"""A spacer in three sizes, from which you choose in the CAD program.

---
api: [API-CONFIGURATION, API-CONFIGURATIONS, API-CUT, API-CYLINDER, API-PARAMETER]
"""

from cbf import Configuration, Configurations, Cylinder, Parameter

outside = Parameter(9)
bore = Parameter(4.5)
height = Parameter(10)

spacer = Cylinder(d=outside, h=height) - Cylinder(d=bore, h=height + 1)

model = Configurations(
    spacer,
    Configuration("M3", outside=7, bore=3.4),
    Configuration("M4"),
    Configuration("M5", outside=10, bore=5.5, height=12),
    active="M4",
)
