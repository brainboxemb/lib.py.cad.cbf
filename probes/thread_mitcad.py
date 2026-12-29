"""Draw the groove of a thread in MitCAD.

---
id: PROBE-THREAD-02
question: How large is a modeled thread, and where does it stop?
program: mitcad
version: 0.98.0
conclusion: >-
  It drills the smallest diameter of the thread and cuts the groove in that, down to the
  bottom. The diameter that we give does not matter. An unknown size is refused.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

BLIND = {"extent": {"type": "distance", "depth": 6}, "flat": True}
EXPECTED = {
    "through": 229.572,
    "through, diameter of 20": 229.572,
    "6 deep": 137.743,
    "6 deep, thread of 4": 129.813,
    "left-hand": 229.572,
    "M6.5": "refused",
}


def observe():
    return {
        "through": _removed({}),
        "through, diameter of 20": _removed({}, diameter=20),
        "6 deep": _removed({}, **BLIND),
        "6 deep, thread of 4": _removed({"length": 4}, **BLIND),
        "left-hand": _removed({"right_handed": False}),
        "M6.5": _removed({"designation": "M6.5"}),
    }


def _removed(thread, **options):
    """Return the volume that a hole takes out of a plate of 60 x 40 x 10."""
    place = {"type": "face", "body": "F1.b0", "face": "F1:top", "points": [[10, 0, 10]]}
    hole = {
        "type": "hole",
        "placement": place,
        "diameter": 6,
        "extent": {"type": "through_all"},
        "thread": {"designation": "M6", "modeled": True, **thread},
        **options,
    }
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 10).at(z=5).node))
        try:
            cad.design.run(Command("add_feature", {"uid": "F2", "def": hole}))
        except BackendError:
            return "refused"
        return round(24000 - sum(one.volume for one in cad.measure()), 3)
