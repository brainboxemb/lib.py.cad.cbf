"""Repeat steps on the timeline of MitCAD: a cut or a join, also with its finish.

---
id: PROBE-PATTERN-08
question: Which steps can a pattern repeat, and does the number of copies follow?
program: mitcad
version: 0.98.0
conclusion: >-
  A cut and a join that a shape does at once, also together with a chamfer or a fillet.
  The count can follow a parameter, more and fewer and back again. A pattern of a pattern
  is right when the first step is repeated along. It cannot repeat a combine, so a shape
  that is made as a body first cannot be repeated as a step. A direct cut that hits
  nothing is refused.
---
"""

import math

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.errors import BackendError
from cbf.ir import Frame

PLATE = 200 * 40 * 10
HOLE = math.pi * 4**2 * 6
CONE = math.pi * 4**2 * (5 + 3 / 3)
RIM = math.pi * (61 / 3 - 16)
COUNTS = (3, 5, 2, 3)

EXPECTED = {
    "cylinder, cut": [round(PLATE - n * HOLE, 2) for n in COUNTS],
    "cylinder, join": [round(PLATE + n * HOLE, 2) for n in COUNTS],
    "revolve, cut": [round(PLATE - n * CONE, 2) for n in COUNTS],
    "revolve, join": [round(PLATE + n * CONE, 2) for n in COUNTS],
    "cut and chamfer": [round(PLATE - n * (HOLE + RIM), 2) for n in COUNTS],
    "pattern of a pattern": [round(PLATE - 2 * n * HOLE, 2) for n in COUNTS],
    "combine": "cannot be patterned",
    "a cut that hits nothing": "does not cut into any",
}


def observe():
    return {
        "cylinder, cut": _counts(_cylinder("cut")),
        "cylinder, join": _counts(_cylinder("join")),
        "revolve, cut": _counts(_revolve("cut")),
        "revolve, join": _counts(_revolve("join")),
        "cut and chamfer": _counts(_cut_and_chamfer),
        "pattern of a pattern": _counts(_twice),
        "combine": _refused(_combine, "cannot be patterned"),
        "a cut that hits nothing": _refused(
            _cylinder("cut", x=300), "does not cut into any"
        ),
    }


def _counts(steps):
    """Repeat steps, and measure after every change of the count."""
    with MitCad() as cad:
        cad.design.run(Command("add_parameter", {"name": "n", "value": "3"}))
        _add(cad, "F1", shape(ir.Box(200, 40, 10), Frame(origin=(0, 0, -5))))
        _add(cad, "F9", _row("n", 30, "x"), features=steps(cad))
        found = []
        for count in COUNTS:
            changed = {"name": "n", "value": str(count)}
            cad.design.run(Command("set_parameter", changed))
            found.append(round(sum(one.volume for one in cad.measure()), 2))
        return found


def _refused(steps, reason):
    try:
        _counts(steps)
    except BackendError as error:
        return reason if reason in str(error) else str(error)
    return "done"


def _add(cad, uid, definition, operation="new_body", features=()):
    if features:
        definition = {**definition, "compute": "identical"}
        definition["objects"] = {"type": "features", "features": features}
    elif operation:
        bodies = [] if operation == "new_body" else ["F1.b0"]
        definition = {**definition, "operation": operation, "participants": bodies}
    cad.design.run(Command("add_feature", {"uid": uid, "def": definition}))


def _row(count, step, axis):
    way = {"axis": {"type": "origin", "axis": axis}, "quantity": count}
    kind = {"type": "rectangular_pattern", "distance_type": "spacing"}
    return {**kind, "direction1": {**way, "distance": step}}


def _cylinder(operation, x=-80):
    def steps(cad):
        lies = Frame(origin=(x, 0, -3 if operation == "cut" else 3))
        _add(cad, "F2", shape(ir.Cylinder(8, 6), lies), operation)
        return ["F2"]

    return steps


def _revolve(operation):
    def steps(cad):
        down = -1 if operation == "cut" else 1
        corners = [[0, -down], [4, -down], [4, 5 * down], [0, 8 * down]]
        points = [
            {"id": f"p{number}", "type": "point", "at": at}
            for number, at in enumerate(corners, 1)
        ]
        lines = [
            {"id": f"c{one + 4}", "type": "line", "start": f"p{one}", "end": f"p{end}"}
            for one, end in ((1, 2), (2, 3), (3, 4), (4, 1))
        ]
        lies = {"origin": [-80, 0, 0], "x_axis": [1, 0, 0], "y_axis": [0, 0, 1]}
        sketch = {"type": "sketch", "plane": "xy", "frame": lies}
        parts = {"entities": points + lines, "constraints": [], "dimensions": []}
        _add(cad, "F2", {**sketch, **parts}, operation=None)
        (area,) = cad.design.query("profiles", sketch="F2")
        areas = [{"sketch": "F2", "region": area["region"]}]
        axis = {"origin": [-80, 0, 0], "direction": [0, 0, 1]}
        turn = {"type": "revolve", "extent": {"type": "full"}, "axis": axis}
        _add(cad, "F3", {**turn, "profiles": areas}, operation)
        return ["F3"]

    return steps


def _cut_and_chamfer(cad):
    first = _cylinder("cut")(cad)
    edges = [edge["name"] for edge in cad.design.query("edges", body="F1.b0")]
    rim = [name for name in edges if "F1:top" in name and "F2:" in name]
    size = {"type": "equal_distance", "distance": 1}
    chamfer = {"type": "chamfer", "body": "F1.b0", "edges": rim, "size": size}
    _add(cad, "F3", chamfer, operation=None)
    return [*first, "F3"]


def _twice(cad):
    first = _cylinder("cut")(cad)
    _add(cad, "F3", _row(2, 10, "y"), features=first)
    return [*first, "F3"]


def _combine(cad):
    _add(cad, "F2", shape(ir.Cylinder(8, 6), Frame(origin=(-80, 0, -3))))
    kept = {"keep_tools": False, "new_component": False}
    combine = {"type": "combine", "target": "F1.b0", "tools": ["F2.b0"], **kept}
    _add(cad, "F3", {**combine, "operation": "cut"}, operation=None)
    return ["F3"]
