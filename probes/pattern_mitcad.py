"""Repeat bodies with a pattern of MitCAD, and cut with all of them at once.

---
id: PROBE-PATTERN-02
question: Can one cut use a pattern of bodies, with names that we can read?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes. One cut with the first body and all copies is right, also when it splits the
  solid or when a copy misses. The name of a copied face holds the name of the first
  one, as in F3:inst1(F2:side0). A pattern of a pattern puts one more around it. In a
  grid the first direction counts first. Copies can be left out by that number, but not
  the first body, and the others keep theirs, also in the number of the body.
---
"""

import math

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.errors import BackendError
from cbf.ir import Frame

HOLE = math.pi * 4**2 * 10
CYLINDER = ir.Cylinder(8, 20)
EXPECTED = {
    "row": [round(100 * 40 * 10 - 4 * HOLE, 3)],
    "faces of the row": [
        "F2:side0",
        "F3:inst1(F2:side0)",
        "F3:inst2(F2:side0)",
        "F3:inst3(F2:side0)",
    ],
    "row that splits": [1600.0, 1600.0, 2800.0, 2800.0],
    "copy that misses": [round(60 * 40 * 10 - 3 * HOLE, 3)],
    "ring, then a row of it": 12,
    "faces of the last copy": [
        "F3:inst1(F2:inst5(F1:bottom))",
        "F3:inst1(F2:inst5(F1:side0))",
    ],
    "first copy in a grid": "first direction",
    "two places left out of six": [[0, 0], [0, 40], [30, 0], [60, 40]],
    "leave out the first": "refused",
    "bodies without the first copy of two bodies": ["F3.b2", "F3.b3"],
}


def observe():
    row, faces = _cut(ir.Box(100, 40, 10), CYLINDER, -30, 4)
    ring = ["F1.b0", *(f"F2.b{number}" for number in range(5))]
    turn = {"axis": _origin("z"), "quantity": 6, "angle": 2 * math.pi}
    nested = [
        _make("F1", CYLINDER, 35),
        _pattern("F2", ["F1.b0"], type="circular_pattern", **turn),
        _row("F3", ring, direction1=_way("z", 2, 30)),
    ]
    solids, last = _build(nested, "F3.b5")
    return {
        "row": row,
        "faces of the row": [name for name in faces if "F2" in name],
        "row that splits": _cut(ir.Box(100, 10, 10), ir.Box(4, 20, 20), -20, 3)[0],
        "copy that misses": _cut(ir.Box(60, 40, 10), CYLINDER, -20, 4)[0],
        "ring, then a row of it": len(solids),
        "faces of the last copy": last[:2],
        "first copy in a grid": _first_in_grid(),
        "two places left out of six": _left_out(),
        "leave out the first": _leave_out_the_first(),
        "bodies without the first copy of two bodies": _numbers_left(),
    }


def _cut(plate, tool, x, count):
    """Cut a plate with a tool and its copies, 20 mm apart along x."""
    combine = {
        "type": "combine",
        "target": "F1.b0",
        "tools": ["F2.b0", *(f"F3.b{number}" for number in range(count - 1))],
        "operation": "cut",
        "keep_tools": False,
        "new_component": False,
    }
    commands = [
        _make("F1", plate, 0),
        _make("F2", tool, x),
        _row("F3", ["F2.b0"], direction1=_way("x", count, 20)),
        _add("F4", combine),
    ]
    solids, faces = _build(commands, "F1.b0")
    return sorted(round(solid.volume, 3) for solid in solids), faces


def _first_in_grid():
    ways = {"direction1": _way("x", 2, 30), "direction2": _way("y", 2, 40)}
    solids, _ = _build(
        [_make("F1", CYLINDER, 0), _row("F2", ["F1.b0"], **ways)], "F1.b0"
    )
    return "first direction" if solids[1].minimum[0] > 20 else "second direction"


def _left_out():
    """Leave out the last of the first row, and the middle of the second row."""
    ways = {"direction1": _way("x", 3, 30), "direction2": _way("y", 2, 40)}
    row = _row("F2", ["F1.b0"], **ways, suppressed_elements=[2, 4])
    solids, _ = _build([_make("F1", CYLINDER, 0), row], "F1.b0")
    return sorted([round(one.minimum[axis] + 4) for axis in (0, 1)] for one in solids)


def _leave_out_the_first():
    ways = {"direction1": _way("x", 3, 30), "suppressed_elements": [0]}
    try:
        _build([_make("F1", CYLINDER, 0), _row("F2", ["F1.b0"], **ways)], "F1.b0")
    except BackendError:
        return "refused"
    return "done"


def _numbers_left():
    """Repeat two bodies twice, and leave out the first copy."""
    first = [_make(f"F{number}", CYLINDER, 9 * number) for number in (1, 2)]
    ways = {"direction1": _way("y", 3, 30), "suppressed_elements": [1]}
    with MitCad() as cad:
        cad.send([*first, _row("F3", ["F1.b0", "F2.b0"], **ways)])
        return sorted(body for body in cad.design.bodies() if body.startswith("F3"))


def _build(commands, body):
    with MitCad() as cad:
        cad.send(commands)
        faces = cad.design.query("faces", body=body)
        return cad.measure(), sorted(name for face in faces for name in face["names"])


def _make(uid, solid, x):
    definition = shape(solid, Frame().moved((x, 0.0, 0.0)))
    return _add(uid, {**definition, "operation": "new_body", "participants": []})


def _row(uid, bodies, **ways):
    kind = {"type": "rectangular_pattern", "distance_type": "spacing"}
    return _pattern(uid, bodies, **kind, **ways)


def _pattern(uid, bodies, **definition):
    objects = {"type": "bodies", "bodies": bodies}
    return _add(uid, {"objects": objects, **definition})


def _way(axis, count, distance):
    return {"axis": _origin(axis), "quantity": count, "distance": distance}


def _origin(axis):
    return {"type": "origin", "axis": axis}


def _add(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
