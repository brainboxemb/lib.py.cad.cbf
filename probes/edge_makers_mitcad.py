"""Ask MitCAD which shape made the faces next to an edge.

---
id: PROBE-EDGE-03
question: Does an edge still tell which shapes made its faces after they are combined?
program: mitcad
version: 0.86.0
conclusion: >-
  Yes. A face keeps the number of the shape that made it, also after a cut, and when a
  slot splits it. Two flush faces that become one keep both names.
---
"""

from cbf import Box, Cylinder
from cbf.backends import MitCad

EXPECTED = {
    "rim of a hole": ["E{F1:top|F2:side0}"],
    "foot of a boss": ["E{F1:top|F2:side0}"],
    "sides of a slot at the top": ["E{F1:top#0|F2:side3}", "E{F1:top#1|F2:side1}"],
    "top of two flush boxes": ["F1:top", "F2:top"],
}


def observe():
    plate = Box(60, 40, 10)
    return {
        "rim of a hole": _shared_edges(plate - Cylinder(d=8, h=40)),
        "foot of a boss": _shared_edges(plate + Cylinder(d=8, h=40).move(z=25)),
        "sides of a slot at the top": _shared_edges(plate - Box(4, 60, 4).move(z=4)),
        "top of two flush boxes": _top(plate + Box(20, 40, 10).move(x=40)),
    }


def _shared_edges(solid):
    """Return the edges at the top of the plate that the second shape made."""
    names = [edge["name"] for edge in _topology(solid, "edges")]
    return sorted(name for name in names if "F1:top" in name and "|F2:" in name)


def _top(solid):
    names = [face["names"] for face in _topology(solid, "faces")]
    return sorted(next(group for group in names if "F1:top" in group))


def _topology(solid, kind):
    with MitCad() as cad:
        cad.send(cad.translate(solid.node))
        return cad.query({"query": kind, "body": "F1.b0"})
