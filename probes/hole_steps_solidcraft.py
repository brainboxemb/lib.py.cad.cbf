"""Repeat the hole command of SolidCraft, and look at the names of its faces.

---
id: PROBE-HOLE-05
question: Can a pattern repeat a hole, and how do its faces show which hole it is?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes, through, blind or with a countersink. The name of a face has the point of the
  sketch, and then the part of the hole.
---
"""

import math

import solidcraft

PLATE = 200 * 40 * 10
SINK = math.pi * (56 / 3)

EXPECTED = {
    "through": round(PLATE - 4 * math.pi * 4**2 * 10, 2),
    "blind": round(PLATE - 4 * math.pi * 4**2 * 6, 2),
    "countersink": round(PLATE - 4 * (math.pi * 4**2 * 10 + SINK), 2),
    "faces of a countersink": ["F3:point:p1:bore:side:0", "F3:point:p1:csink:side:0"],
}


def observe():
    sink = {"type": "countersink", "cs_diameter": 12, "cs_angle": 90}
    return {
        "through": _row()[0],
        "blind": _row(depth=6)[0],
        "countersink": _row(**sink)[0],
        "faces of a countersink": _row(**sink)[1],
    }


def _row(**options):
    """Drill a plate on a point of a sketch, and repeat that hole three times more."""
    with solidcraft.headless() as design:
        box = {"length": 200, "width": 40, "height": 10, "corner": [-100, -20, 0]}
        design.cmd.solid.box(**box, operation="new", body_name="Plate")
        plane = {"origin": [0, 0, 10], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
        design.cmd.sketch.create(plane=plane, name="Points")
        design.cmd.sketch.point(point=[-60, 0])
        design.cmd.sketch.finish()
        place = {"sketch": "Points", "targets": ["Plate"]}
        design.cmd.solid.hole(**place, diameter=8, name="Hole", **options)
        way = {"dir1": [1, 0, 0], "count1": 4, "spacing1": 20}
        design.cmd.solid.pattern.rectangular(features=["Hole"], **way)
        faces = [one["name"] for one in design.body_topology(body="Plate")["faces"]]
        volume = design.measure()["total"]["volume_mm3"]
        return round(volume, 2), sorted(
            one for one in faces if "p1" in one and one.count(".") == 0
        )
