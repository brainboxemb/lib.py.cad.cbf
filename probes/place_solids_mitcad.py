"""Place rotated shapes directly in MitCAD.

---
id: PROBE-PLACE-02
question: Can one command create a shape in any direction and cut with it?
program: mitcad
version: 0.86.0
conclusion: >-
  Yes, for a box as well as a cylinder. The plane of a shape takes an origin
  and any direction. We may choose the id of a feature, and its body is then
  always <id>.b0.
---
"""

import math

from cbf.backends import Command, MitCad

HALF = math.sqrt(0.5)
EXPECTED = {
    "bodies": ["F1.b0"],
    "volume": round(40 * 40 * 10 - 10 * 10 * 10 - math.pi * 2**2 * 15, 6),
}


def observe():
    plate = _shape("box", [0, 0, -5], [0, 0, 1], [1, 0, 0])
    plate |= {"corner": [-20, -20], "length": 40, "width": 40, "height": 10}
    turned = _shape("box", [0, 0, -15], [0, 0, 1], [HALF, HALF, 0])
    turned |= {"corner": [-5, -5], "length": 10, "width": 10, "height": 30}
    bore = _shape("cylinder", [15, 20, 0], [0, -1, 0], [1, 0, 0])
    bore |= {"center": [0, 0], "diameter": 4, "height": 15}
    cut = {"operation": "cut", "participants": ["F1.b0"]}
    with MitCad() as cad:
        cad.send(
            [
                _feature("F1", plate | {"operation": "new_body", "participants": []}),
                _feature("F2", turned | cut),
                _feature("F3", bore | cut),
            ]
        )
        bodies = cad.query({"query": "bodies", "properties": True})
    return {
        "bodies": [body["uid"] for body in bodies],
        "volume": round(sum(body["volume"] for body in bodies), 6),
    }


def _shape(kind, origin, normal, x_axis):
    plane = {"origin": origin, "normal": normal, "x_axis": x_axis}
    return {"type": kind, "plane": plane, "symmetric": False}


def _feature(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
