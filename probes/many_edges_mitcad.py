"""Ask MitCAD for the faces and edges of a solid that has many.

---
id: PROBE-EDGE-05
question: Can you ask for the faces and edges of a large solid one part after another?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes, with offset and limit. Every part tells where it starts and how many there are in
  total, and the parts together are the whole list. Without them 0.98.0 gives the whole
  list, but 0.100.0 only the first 40.
---
"""

from cbf import Box, Cylinder, Rectangular
from cbf.backends import MitCad

EXPECTED = {
    "faces": {"parts": [40, 30], "starts": [0, 40], "total": [70, 70], "double": 0},
    "edges": {"parts": [150, 54], "starts": [0, 150], "total": [204, 204], "double": 0},
}


def observe():
    hole = Cylinder(d=4, h=30)
    grid = Rectangular(8, 8, x=10, y=10, centered=True)
    plate = Box(90, 90, 5) - hole.pattern(grid)
    with MitCad() as cad:
        cad.send(cad.translate(plate.node))
        (body,) = cad.design.bodies()
        return {
            "faces": _in_two_parts(cad.design, "faces", body, 40),
            "edges": _in_two_parts(cad.design, "edges", body, 150),
        }


def _in_two_parts(design, kind, body, limit):
    parts = [
        design.query(kind, body=body, offset=offset, limit=limit)
        for offset in (0, limit)
    ]
    numbers = [row["index"] for part in parts for row in part[kind]]
    return {
        "parts": [len(part[kind]) for part in parts],
        "starts": [part["offset"] for part in parts],
        "total": [part["total"] for part in parts],
        "double": len(numbers) - len(set(numbers)),
    }
