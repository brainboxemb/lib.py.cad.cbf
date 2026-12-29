"""Cut beside a shape in MitCAD.

---
id: PROBE-CUT-02
question: What happens when a cut does not touch the shape?
program: mitcad
version: 0.98.0
conclusion: >-
  A box that cuts directly fails when it misses. A separate combine accepts it
  and leaves the shape as it was.
---
"""

from cbf.backends import Command, MitCad
from cbf.errors import BackendError

EXPECTED = {"direct cut": "refused", "combine": 1000.0}


def observe():
    return {
        "direct cut": _volume(
            [_box("F2", 50, 5, {"operation": "cut", "participants": ["F1.b0"]})]
        ),
        "combine": _volume([_box("F2", 50, 5, NEW), COMBINE]),
    }


NEW = {"operation": "new_body", "participants": []}
COMBINE = Command(
    "add_feature",
    {
        "uid": "F3",
        "def": {
            "type": "combine",
            "target": "F1.b0",
            "tools": ["F2.b0"],
            "operation": "cut",
            "keep_tools": False,
            "new_component": False,
        },
    },
)


def _volume(commands):
    with MitCad() as cad:
        try:
            cad.send([_box("F1", 0, 10, NEW), *commands])
        except BackendError:
            return "refused"
        return round(sum(solid.volume for solid in cad.measure()), 6)


def _box(uid, x, size, result):
    definition = {
        "type": "box",
        "plane": "xy",
        "corner": [x, 0],
        "length": size,
        "width": size,
        "height": size,
        "symmetric": False,
    }
    return Command("add_feature", {"uid": uid, "def": definition | result})
