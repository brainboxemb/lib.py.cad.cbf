"""Make holes with the hole feature of MitCAD.

---
id: PROBE-HOLE-02
question: Which holes does MitCAD make itself, and what do they need for a place?
program: mitcad
version: 0.98.0
conclusion: >-
  All of them, in one command, also with several places at once. It needs a face and
  points on it; a hole beside the face is refused. A blind hole gets a point of 118
  degrees, or of another angle, unless it is flat. A thread sets the bore to its
  smallest diameter, 4.917 mm for M6, and ignores the diameter that we give. Other
  bodies in the way are drilled too, unless we name the body. It has a table of sizes
  for screws.
---
"""

import math

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

HALF_PI = math.pi / 2
BLIND = {"type": "distance", "depth": 5}
M6 = {"designation": "M6x1", "class": "6H", "modeled": False}


def _round(diameter, depth):
    return math.pi / 4 * diameter**2 * depth


EXPECTED = {
    "through": round(_round(8, 10), 3),
    "blind, flat": round(_round(8, 5), 3),
    "blind, point of 118 degrees": 291.597,
    "blind, point of 60 (it goes through) and 135 degrees": [364.908, 279.088],
    "counterbore": round(_round(5, 6) + _round(10, 4), 3),
    "countersink": 261.799,
    "from the side": round(_round(4, 60), 3),
    "three holes in one command": round(3 * _round(5, 10), 3),
    "half over the edge": round(_round(8, 10) / 2, 3),
    "beside the face": "refused",
    "thread M6": 189.921,
    "thread M6, diameter given": 189.921,
    "thread M6, modeled": 229.572,
    "a second body below": [502.655, 502.655],
    "a second body below, one named": [0.0, 502.655],
    "faces of a counterbore": [
        "F2:hole0.cbore_floor",
        "F2:hole0.cbore_wall",
        "F2:hole0.wall",
    ],
    "clearance for M6": {"fine": 6.4, "normal": 6.6, "coarse": 7.0},
    "counterbore for M6": {"diameter": 11.0, "depth": 6.4},
}


def observe():
    bore = {"type": "counterbore", "diameter": 10, "depth": 4}
    sink = {"type": "countersink", "diameter": 10, "angle": HALF_PI}
    row = [[-20, 0, 10], [0, 0, 10], [20, 0, 10]]
    side = {"face": "side1", "points": [[30, 0, 5]]}
    threaded = {"thread": {**M6, "modeled": True}}
    return {
        "through": _removed(8),
        "blind, flat": _removed(8, extent=BLIND, flat=True),
        "blind, point of 118 degrees": _removed(8, extent=BLIND),
        "blind, point of 60 (it goes through) and 135 degrees": [
            _removed(8, extent=BLIND, tip_angle=math.radians(angle))
            for angle in (60, 135)
        ],
        "counterbore": _removed(5, kind=bore),
        "countersink": _removed(5, kind=sink),
        "from the side": _removed(4, **side),
        "three holes in one command": _removed(5, points=row),
        "half over the edge": _removed(8, points=[[30, 0, 10]]),
        "beside the face": _removed(8, points=[[50, 0, 10]]),
        "thread M6": _removed(5, thread=M6),
        "thread M6, diameter given": _removed(5.2, thread=M6),
        "thread M6, modeled": _removed(5, **threaded),
        "a second body below": _two_bodies(),
        "a second body below, one named": _two_bodies(participants=["F1.b0"]),
        "faces of a counterbore": _faces(5, kind=bore),
        **_sizes(),
    }


def _removed(diameter, face="top", **options):
    """Return the volume that a hole takes out of a plate of 60 x 40 x 10."""
    try:
        with MitCad() as cad:
            _drill(cad, diameter, face, **options)
            return round(24000 - sum(one.volume for one in cad.measure()), 3)
    except BackendError:
        return "refused"


def _drill(cad, diameter, face="top", points=None, **options):
    cad.send(cad.translate(Box(60, 40, 10).at(z=5).node))
    place = {"type": "face", "body": "F1.b0", "face": f"F1:{face}"}
    options.setdefault("extent", {"type": "through_all"})
    hole = {
        "type": "hole",
        "placement": {**place, "points": points or [[10, 0, 10]]},
        "diameter": diameter,
        **options,
    }
    # The design runs it, because the builder would check the points first.
    cad.design.run(Command("add_feature", {"uid": "F2", "def": hole}))


def _two_bodies(**options):
    """Drill through a plate with a second plate 10 mm below it."""
    try:
        with MitCad() as cad:
            cad.send(cad.translate(Box(60, 40, 10).at(z=5).node))
            lower = cad.translate(Box(60, 40, 10).at(z=-15).node)
            (command,) = lower
            params = {**command.params, "uid": "F2"}
            cad.send([Command("add_feature", params)])
            place = {"type": "face", "body": "F1.b0", "face": "F1:top"}
            hole = {
                "type": "hole",
                "placement": {**place, "points": [[10, 0, 10]]},
                "diameter": 8,
                "extent": {"type": "through_all"},
                **options,
            }
            cad.design.run(Command("add_feature", {"uid": "F3", "def": hole}))
            return sorted(round(24000 - one.volume, 3) for one in cad.measure())
    except BackendError:
        return "refused"


def _faces(diameter, **options):
    with MitCad() as cad:
        _drill(cad, diameter, **options)
        faces = cad.design.query("faces", body="F1.b0")
        return sorted(
            name for one in faces for name in one["names"] if name.startswith("F2")
        )


def _sizes():
    with MitCad() as cad:
        (size,) = cad.design.query("hole_sizes", size="M6")["sizes"]
        return {
            "clearance for M6": size["clearance"],
            "counterbore for M6": size["counterbore"],
        }
