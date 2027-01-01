"""Mirror steps on the timeline of MitCAD: a cut, a join, a hole and a combine.

---
id: PROBE-MIRROR-06
question: Which steps can a mirror repeat, and does the image follow a parameter?
program: mitcad
version: 0.98.0
conclusion: >-
  A cut, a join and a hole, also together with a chamfer. After a change of the
  diameter the image has the new diameter too. It refuses to mirror a combine.
---
"""

import math

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.errors import BackendError
from cbf.ir import Frame

PLATE = 200 * 40 * 10
HOLE = math.pi * 4**2 * 10
SMALL = math.pi * 3**2 * 10
RIM = math.pi * (61 / 3 - 16)

EXPECTED = {
    "cut, then another diameter": [
        round(PLATE - 2 * HOLE, 2),
        round(PLATE - 2 * SMALL, 2),
    ],
    "join": [round(PLATE + 2 * HOLE, 2)],
    "cut and chamfer": [round(PLATE - 2 * (HOLE + RIM), 2)],
    "hole": [round(PLATE - 2 * HOLE, 2)],
    "combine": "cannot be patterned",
}


def observe():
    return {
        "cut, then another diameter": _mirror(_cylinder("cut", 0), diameter="6 mm"),
        "join": _mirror(_cylinder("join", 10)),
        "cut and chamfer": _mirror(_cut_and_chamfer),
        "hole": _mirror(_hole),
        "combine": _refused(_combine),
    }


def _mirror(steps, diameter=None):
    """Make steps in a plate, mirror them, and measure; then change the diameter."""
    with MitCad() as cad:
        cad.design.run(Command("add_parameter", {"name": "size", "value": "8 mm"}))
        _add(cad, "F1", shape(ir.Box(200, 40, 10), Frame()), "new_body")
        objects = {"type": "features", "features": steps(cad)}
        mirror = {"type": "mirror", "objects": objects, "plane": "yz"}
        _add(cad, "F9", {**mirror, "compute": "identical", "combine": False})
        found = [_volume(cad)]
        if diameter:
            changed = {"name": "size", "value": diameter}
            cad.design.run(Command("set_parameter", changed))
            found.append(_volume(cad))
        return found


def _refused(steps):
    try:
        return _mirror(steps)
    except BackendError as error:
        reason = EXPECTED["combine"]
        return reason if reason in str(error) else str(error)


def _volume(cad):
    return round(sum(one.volume for one in cad.measure()), 2)


def _add(cad, uid, definition, operation=None):
    if operation:
        bodies = [] if operation == "new_body" else ["F1.b0"]
        definition = {**definition, "operation": operation, "participants": bodies}
    cad.design.run(Command("add_feature", {"uid": uid, "def": definition}))


def _cylinder(operation, z):
    def steps(cad):
        lies = Frame(origin=(-60, 0, z))
        _add(
            cad,
            "F2",
            {**shape(ir.Cylinder(8, 10), lies), "diameter": "size"},
            operation,
        )
        return ["F2"]

    return steps


def _cut_and_chamfer(cad):
    _cylinder("cut", 0)(cad)
    edges = [edge["name"] for edge in cad.design.query("edges", body="F1.b0")]
    rim = [name for name in edges if "F1:top" in name and "F2:" in name]
    size = {"type": "equal_distance", "distance": 1}
    _add(cad, "F3", {"type": "chamfer", "body": "F1.b0", "edges": rim, "size": size})
    return ["F2", "F3"]


def _hole(cad):
    place = {"type": "face", "body": "F1.b0", "face": "F1:top", "points": [[-60, 0, 5]]}
    how = {"extent": {"type": "through_all"}, "participants": ["F1.b0"]}
    _add(cad, "F2", {"type": "hole", "placement": place, "diameter": 8, **how})
    return ["F2"]


def _combine(cad):
    _add(cad, "F2", shape(ir.Cylinder(8, 30), Frame(origin=(-60, 0, 0))), "new_body")
    bodies = {"type": "combine", "target": "F1.b0", "tools": ["F2.b0"]}
    how = {"operation": "cut", "keep_tools": False, "new_component": False}
    _add(cad, "F3", {**bodies, **how})
    return ["F3"]
