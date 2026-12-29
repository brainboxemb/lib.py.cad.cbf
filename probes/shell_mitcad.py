"""Hollow several solids in MitCAD.

---
id: PROBE-SHELL-04
question: What can MitCAD make hollow, and what if a wall does not fit?
program: mitcad
version: 0.98.0
conclusion: >-
  One feature does it, with one, several or no faces open, and also with walls to the
  outside. A hole gets a wall around it. With all sides open it stays one body of two
  pieces. A wall that leaves no room is refused, but a part of the solid without room is
  left full. A fillet or a chamfer around the bottom may break through the wall without
  an error; the new face then has no distance to the faces inside.
---
"""

import math

from cbf import Box, Cylinder
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

BOX = Box(90, 60, 30)
SIDES = ["F1:side0", "F1:side1", "F1:side2", "F1:side3"]
BOTTOM = [f"E{{F1:bottom|{side}}}" for side in SIDES]
UPRIGHT = [f"E{{F1:side{a}|F1:side{b}}}" for a, b in ("01", "12", "23", "03")]
EXPECTED = {
    "top open": [27152.0],
    "closed": [36784.0],
    "top and front open": [22336.0],
    "all sides open": [21600.0],
    "top open, walls outside": [30512.0],
    "with a hole": [round(27152 + math.pi * (49 * 28 - 25 * 30), 3)],
    "wall as thick as half the width": "refused",
    "a narrow part without room, is anything left full": True,
    "distance to the inside after a fillet of 5, 6.8 and 8": [0.757, 0.012, 0.0],
    "distance to the inside after a chamfer of 3.9 and 5": [0.071, 0.0],
    "chamfer of 5 at the upright edges": "refused",
}


def observe():
    neck = BOX + Box(40, 6, 6).at(x=65) + Box(30, 30, 30).at(x=95)
    return {
        "top open": _hollow(["F1:top"]),
        "closed": _hollow([]),
        "top and front open": _hollow(["F1:top", "F1:side0"]),
        "all sides open": _hollow(SIDES),
        "top open, walls outside": _hollow(["F1:top"], inside=0, outside=2),
        "with a hole": _hollow(["F1:top"], BOX - Cylinder(d=10, h=40)),
        "wall as thick as half the width": _hollow(["F1:top"], inside=30),
        # The bar of 6 x 6 is full, and both blocks have a hollow of their own.
        "a narrow part without room, is anything left full": _hollow([], neck, inside=4)
        == [90 * 60 * 30 - 82 * 52 * 22 + 30**3 - 22**3 + 6 * 6 * 35],
        "distance to the inside after a fillet of 5, 6.8 and 8": [
            _distance(type="fillet", radius=radius) for radius in (5, 6.8, 8)
        ],
        "distance to the inside after a chamfer of 3.9 and 5": [
            _distance(type="chamfer", size=_equal(size)) for size in (3.9, 5)
        ],
        "chamfer of 5 at the upright edges": _hollow(
            ["F1:top"], after={"type": "chamfer", "edges": UPRIGHT, "size": _equal(5)}
        ),
    }


def _equal(distance):
    return {"type": "equal_distance", "distance": distance}


def _shell(cad, solid, faces, inside=2, outside=0):
    cad.send(cad.translate(solid.node))
    _add(cad, "F8", type="shell", faces=faces, inside=inside, outside=outside)


def _add(cad, uid, **definition):
    params = {"uid": uid, "def": {"body": "F1.b0", **definition}}
    cad.design.run(Command("add_feature", params))


def _hollow(faces, solid=BOX, after=None, **walls):
    try:
        with MitCad() as cad:
            _shell(cad, solid, faces, **walls)
            if after:
                _add(cad, "F9", **after)
            return [round(one.volume, 3) for one in cad.measure()]
    except BackendError:
        return "refused"


def _distance(**finish):
    """Return the least distance between the new faces and those inside."""
    with MitCad() as cad:
        _shell(cad, BOX, ["F1:top"])
        _add(cad, "F9", edges=BOTTOM, **finish)
        names = [face["names"][0] for face in cad.design.query("faces", body="F1.b0")]
        distances = [
            cad.design.query(
                "measure",
                a={"body": "F1.b0", "face": new},
                b={"body": "F1.b0", "face": inside},
            )["between"]["distance"]
            for new in names
            if new.startswith("F9:")
            for inside in names
            if inside.startswith("F8:offset(")
        ]
        return round(min(distances), 3)
