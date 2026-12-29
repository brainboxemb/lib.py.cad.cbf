"""Round edges in MitCAD, and compare the outer sizes before and after.

---
id: PROBE-FILLET-03
question: Does a right fillet ever make a solid longer, wider or higher in MitCAD?
program: mitcad
version: 0.98.0
conclusion: >-
  No, not at outside edges and not in inside corners, also with a large radius and on a
  turned solid. So a solid that did become larger is wrong.
---
"""

from cbf import Axis, Box, Cylinder, Edges
from cbf.backends import MitCad

PLATE = Box(60, 40, 10)
ROD = Cylinder(d=16, h=30).at(z=20)
PIN = Cylinder(d=30, h=20)
TURNED = Box(30, 20, 10).rotate(x=20, z=33)

EXPECTED = {
    "one edge": "not larger",
    "whole top": "not larger",
    "upright edges": "not larger",
    "rim of a cylinder": "not larger",
    "inside corner": "not larger",
    "inside corner, wider than the plate": "not larger",
    "turned solid": "not larger",
}


def observe():
    top = Edges.around(PLATE.top)
    corner = Edges.between(PLATE.top, ROD.side)
    return {
        "one edge": _compare(PLATE, 20, Edges.between(PLATE.top, PLATE.right)),
        "whole top": _compare(PLATE, 10, top),
        "upright edges": _compare(PLATE, 19, Edges.along(PLATE, Axis.Z)),
        "rim of a cylinder": _compare(PIN, 8, Edges.around(PIN.top)),
        "inside corner": _compare(PLATE + ROD, 5, corner),
        "inside corner, wider than the plate": _compare(PLATE + ROD, 20, corner),
        "turned solid": _compare(TURNED, 10, Edges.around(TURNED.top)),
    }


def _compare(solid, radius, edges):
    (low, high), (new_low, new_high) = _box(solid), _box(solid.fillet(radius, edges))
    grown = [old - new for old, new in zip(low, new_low, strict=True)]
    grown += [new - old for old, new in zip(high, new_high, strict=True)]
    return "not larger" if max(grown) < 1e-6 else grown


def _box(solid):
    with MitCad() as cad:
        cad.send(cad.translate(solid.node))
        (found,) = cad.measure()
        return found.minimum, found.maximum
