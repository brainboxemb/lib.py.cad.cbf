"""The tray of another file in two sizes. This file has parameters of its own.

---
api: [API-CONFIGURATION, API-CONFIGURATIONS, API-PARAMETER, API-SOLID]
"""

from tray import Tray

from cbf import Configuration, Configurations, Parameter

size = Parameter(60)
wall = Parameter(3)

model = Configurations(
    Tray(size=size, wall=wall),
    Configuration("Small", size=40),
    Configuration("Large", size=80, wall=4),
)
