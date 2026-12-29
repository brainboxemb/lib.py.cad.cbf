"""Make a cone with two equal ends in MitCAD.

---
id: PROBE-CONE-01
question: Does MitCAD accept a cone with a top as wide as its bottom?
program: mitcad
version: 0.98.0
conclusion: >-
  No, it asks for a cylinder, also when the ends differ by less than a rounding shows. A
  wider or narrower top is fine.
---
"""

from cbf.backends import Command, MitCad
from cbf.errors import BackendError

EXPECTED = {
    "narrower": "built",
    "equal": "refused",
    "nearly equal": "refused",
    "wider": "built",
}


def observe():
    return {
        "narrower": _cone(4),
        "equal": _cone(5),
        "nearly equal": _cone(5 + 1e-10),
        "wider": _cone(6),
    }


def _cone(top_radius):
    definition = {
        "type": "cone",
        "plane": "xy",
        "center": [0, 0],
        "radius": 5,
        "top_radius": top_radius,
        "height": 8,
        "symmetric": False,
        "operation": "new_body",
        "participants": [],
    }
    with MitCad() as cad:
        try:
            cad.send([Command("add_feature", {"uid": "F1", "def": definition})])
        except BackendError:
            return "refused"
        return "built"
