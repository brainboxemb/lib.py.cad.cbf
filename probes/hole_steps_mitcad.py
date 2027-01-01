"""Repeat the hole feature of MitCAD.

---
id: PROBE-HOLE-06
question: Can a pattern repeat a hole, and how do its faces show which hole it is?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes, through, blind or with a countersink. A copied face has the name of the first
  one in it, with the number of the copy, as for any other step.
---
"""

import math

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.ir import Frame

PLATE = 200 * 40 * 10
SINK = math.pi * (56 / 3)
THROUGH = {"type": "through_all"}

EXPECTED = {
    "through": round(PLATE - 4 * math.pi * 4**2 * 10, 2),
    "blind": round(PLATE - 4 * math.pi * 4**2 * 6, 2),
    "countersink": round(PLATE - 4 * (math.pi * 4**2 * 10 + SINK), 2),
    "walls": [
        "F2:hole0.wall",
        "F9:inst1(F2:hole0.wall)",
        "F9:inst2(F2:hole0.wall)",
        "F9:inst3(F2:hole0.wall)",
    ],
}


def observe():
    sink = {"type": "countersink", "diameter": 12, "angle": math.pi / 2}
    volume, walls = _row(THROUGH)
    return {
        "through": volume,
        "blind": _row({"type": "distance", "depth": 6})[0],
        "countersink": _row(THROUGH, kind=sink)[0],
        "walls": walls,
    }


def _row(extent, **options):
    """Drill a plate, and repeat that hole three times more."""
    place = {"type": "face", "body": "F1.b0", "face": "F1:top", "points": [[-60, 0, 5]]}
    hole = {"type": "hole", "placement": place, "diameter": 8, "flat": True}
    way = {"axis": {"type": "origin", "axis": "x"}, "quantity": 4, "distance": 20}
    row = {"type": "rectangular_pattern", "distance_type": "spacing", "direction1": way}
    row["objects"] = {"type": "features", "features": ["F2"]}
    plate = {**shape(ir.Box(200, 40, 10), Frame()), "operation": "new_body"}
    with MitCad() as cad:
        _add(cad, "F1", {**plate, "participants": []})
        bodies = {"participants": ["F1.b0"]}
        _add(cad, "F2", {**hole, "extent": extent, **bodies, **options})
        _add(cad, "F9", {**row, "compute": "identical"})
        faces = cad.design.query("faces", body="F1.b0")
        names = sorted(name for one in faces for name in one["names"])
        volume = round(sum(one.volume for one in cad.measure()), 2)
        return volume, [name for name in names if "wall" in name]


def _add(cad, uid, definition):
    cad.design.run(Command("add_feature", {"uid": uid, "def": definition}))
