"""Repeat shapes on a sketch with a pattern of MitCAD.

---
id: PROBE-PATTERN-04
question: Can we tell which curve on a sketch is a copy of which one?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes. The answer names the new curves in the order in which the first ones were drawn,
  again for every place. A round corner is copied too. Copies cannot be repeated again:
  MitCAD refuses a pattern of a pattern on a sketch. In a grid the second direction
  counts first. A copy can be removed, and the pattern then remembers that place. More
  than 500 copies are fine.
---
"""

import math

from cbf.backends import Command, MitCad
from cbf.errors import BackendError

EXPECTED = {
    "x of each copy of the bottom": [[20, 30], [40, 50]],
    "x of each copy of the right side": [[30, 30], [50, 50]],
    "round corners": 3,
    "negative angle": "clockwise, and the last copy is at the angle",
    "pattern of a pattern": "refused",
    "first copy in a grid": [0, 1],
    "place of the removed copy": [[1, 0]],
    "copies that are left": 4,
    "most copies": {500: "done", 501: "done"},
}
PLANE = {"origin": [0, 0, 0], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}


def observe():
    with MitCad() as cad:
        lines = _rectangle(cad.design)
        corner = _run(cad, "sketch.fillet", points=["p3"], radius=2)
        curves = [*lines, *(one for one in corner if one.startswith("c"))]
        row = {"count": [3, 1], "spacing": [20, 1], "direction": [1, 0]}
        copies = _run(cad, "sketch.rectangular_pattern", entities=curves, **row)
        drawn = _curves(cad)
        ends = [
            [
                sorted(round(point[0]) for point in (one["start"], one["end"]))
                for one in (drawn[copy] for copy in copies[place::5])
            ]
            for place in (0, 1)
        ]
        arcs = [one for one in drawn.values() if one["type"] == "arc"]
    return {
        "x of each copy of the bottom": ends[0],
        "x of each copy of the right side": ends[1],
        "round corners": len(arcs),
        "negative angle": _clockwise(),
        "pattern of a pattern": _nested(),
        **_removed(),
        "most copies": _most_copies(),
    }


def _rectangle(design):
    corners = [[0, 0], [10, 0], [10, 6], [0, 6]]
    points = [
        {"id": f"p{number}", "type": "point", "at": place}
        for number, place in enumerate(corners, 1)
    ]
    ends = [("p1", "p2"), ("p2", "p3"), ("p3", "p4"), ("p4", "p1")]
    lines = [
        {"id": f"c{number}", "type": "line", "start": start, "end": end}
        for number, (start, end) in enumerate(ends, 5)
    ]
    _sketch(design, points + lines)
    return [line["id"] for line in lines]


def _sketch(design, entities):
    definition = {"type": "sketch", "plane": "xy", "frame": PLANE}
    empty = {"constraints": [], "dimensions": []}
    params = {"uid": "F1", "def": {**definition, "entities": entities, **empty}}
    design.run(Command("add_feature", params))


def _circle(design, x):
    center = {"id": "p1", "type": "point", "at": [x, 0]}
    _sketch(
        design, [center, {"id": "c2", "type": "circle", "center": "p1", "radius": 2}]
    )


def _run(cad, name, **params):
    return cad.design.run(Command(name, {"sketch": "F1", **params}))["made"]


def _curves(cad):
    """Return the curves of the sketch, with the places of their points."""
    entities = cad.design.query("sketch", uid="F1")["entities"]
    places = {one["id"]: one["at"] for one in entities if one["type"] == "point"}
    return {
        one["id"]: {
            key: places.get(value, value) if isinstance(value, str) else value
            for key, value in one.items()
        }
        for one in entities
        if one["type"] != "point"
    }


def _clockwise():
    with MitCad() as cad:
        _circle(cad.design, 10)
        turn = {"center": [0, 0], "count": 3, "angle": -math.pi / 2}
        copies = _run(cad, "sketch.circular_pattern", entities=["c2"], **turn)
        x, y = _curves(cad)[copies[-1]]["center"]
    if [round(x), round(y)] == [0, -10]:
        return "clockwise, and the last copy is at the angle"
    return [x, y]


def _nested():
    with MitCad() as cad:
        _circle(cad.design, 0)
        row = {"count": [2, 1], "spacing": [10, 1]}
        copies = _run(cad, "sketch.rectangular_pattern", entities=["c2"], **row)
        turn = {"center": [0, 50], "count": 3}
        try:
            _run(cad, "sketch.circular_pattern", entities=["c2", *copies], **turn)
        except BackendError:
            return "refused"
    return "done"


def _removed():
    """Remove the second copy of a grid of three by two."""
    ways = {"direction": [1, 0], "direction2": [0, 1]}
    size = {"count": [3, 2], "spacing": [10, 20]}
    with MitCad() as cad:
        _circle(cad.design, 0)
        grid = {"entities": ["c2"], **ways, **size}
        copies = _run(cad, "sketch.rectangular_pattern", **grid)
        (before,) = cad.design.query("sketch", uid="F1")["patterns"]
        params = {"sketch": "F1", "items": [copies[1]]}
        cad.design.run(Command("sketch.remove", params))
        (after,) = cad.design.query("sketch", uid="F1")["patterns"]
    return {
        "first copy in a grid": before["copies"][0]["index"],
        "place of the removed copy": after["skipped"],
        "copies that are left": len(after["copies"]),
    }


def _most_copies():
    """Repeat a circle 500 and 501 times."""
    outcomes = {}
    for count in (500, 501):
        with MitCad() as cad:
            _circle(cad.design, 0)
            row = {"count": [count, 1], "spacing": [5, 1], "direction": [1, 0]}
            try:
                _run(cad, "sketch.rectangular_pattern", entities=["c2"], **row)
                outcomes[count] = "done"
            except BackendError:
                outcomes[count] = "refused"
    return outcomes
