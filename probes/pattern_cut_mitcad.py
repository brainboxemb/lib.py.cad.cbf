"""Repeat a cut through everything with a pattern of MitCAD.

---
id: PROBE-PATTERN-06
question: Can the program repeat a cut through everything, and is every copy right?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes, with features in place of bodies. It can leave out places. With its normal way
  to compute, adjust, it goes on with one piece when the solid falls apart, and misses
  the others without an error. With identical every piece is cut, but then a copy that
  turns off the plane of the sketch keeps the length of the first cut. It refuses a
  pattern only when no copy hits anything, and says nothing about a single copy.
---
"""

import math

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.errors import BackendError
from cbf.ir import Frame

EXPECTED = {
    "row": [23520.0],
    "one of four left out": [23520.0],
    "a row that splits, adjust": "a piece is missed",
    "a row that splits, identical": [2400.0, 2400.0, 3200.0, 11200.0],
    "turned off the plane, adjust": [23344.0],
    "turned off the plane, identical": "too short",
    "one copy misses": [23680.0],
    "all copies miss": "refused",
}


def observe():
    skip = {"suppressed_elements": [2]}
    split = [sum(_repeat(70, _row(3, 10), how)) for how in ("adjust", "identical")]
    turned = _repeat(4, _turn(), "identical", (40, 60))
    return {
        "row": _repeat(4, _row(3, 10)),
        "one of four left out": _repeat(4, {**_row(4, 6), **skip}),
        "a row that splits, adjust": "a piece is missed" if split[0] > 19200 else "all",
        "a row that splits, identical": _repeat(70, _row(3, 10)),
        "turned off the plane, adjust": _repeat(4, _turn(), "adjust", (40, 60)),
        "turned off the plane, identical": "too short" if turned[0] > 23344 else "all",
        "one copy misses": _repeat(4, _row(3, 20)),
        "all copies miss": _all_miss(),
    }


def _all_miss():
    try:
        _repeat(4, _row(3, 100))
    except BackendError as error:
        return "refused" if "reaches a body" in str(error) else str(error)
    return "done"


def _row(count, step):
    way = {"axis": _axis("x"), "quantity": count, "distance": step}
    kind = {"type": "rectangular_pattern", "distance_type": "spacing"}
    return {**kind, "direction1": way}


def _turn():
    way = {"axis": _axis("x"), "quantity": 2, "angle": math.pi / 2}
    return {"type": "circular_pattern", **way}


def _axis(axis):
    return {"type": "origin", "axis": axis}


def _repeat(long, pattern, compute="identical", size=(60, 40)):
    """Cut a slot of 4 mm wide through a plate of 10 mm, and repeat that cut."""
    plate = {**shape(ir.Box(*size, 10), Frame()), "operation": "new_body"}
    lies = {"origin": [0, 0, 5], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
    sketch = {"type": "sketch", "plane": "xy", "frame": lies, "entities": []}
    corners = {"a": [-2, -long / 2], "b": [2, long / 2]}
    with MitCad() as cad:
        design = cad.design
        design.run(_add("F1", {**plate, "participants": []}))
        design.run(_add("F2", {**sketch, "constraints": [], "dimensions": []}))
        draw = {"sketch": "F2", "mode": "two_point", **corners}
        design.run(Command("sketch.rectangle", draw))
        (area,) = design.query("profiles", sketch="F2")
        cut = {
            "type": "extrude",
            "extent": {"type": "through_all", "both_sides": False},
            "flip": True,
            "profiles": [{"sketch": "F2", "region": area["region"]}],
            "operation": "cut",
            "participants": ["F1.b0"],
        }
        design.run(_add("F3", cut))
        if pieces := [body for body in design.bodies() if body != "F1.b0"]:
            join = {"type": "combine", "target": "F1.b0", "tools": pieces}
            kept = {"keep_tools": False, "new_component": False, "one_body": True}
            design.run(_add("F4", {**join, "operation": "join", **kept}))
        objects = {"type": "features", "features": ["F3"]}
        design.run(_add("F5", {**pattern, "objects": objects, "compute": compute}))
        return sorted(round(one.volume, 3) for one in cad.measure())


def _add(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
