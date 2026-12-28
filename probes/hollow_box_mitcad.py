"""Hollow a box with round corners in MitCAD and round its outer rim.

---
id: PROBE-SHELL-02
question: Can the rim of a hollow box be chosen with the top and the sides of the box?
program: mitcad
version: 0.86.0
conclusion: >-
  Yes. The strip that is left at the open top is named after the top. The faces inside
  get a name of their own, so the outer and the inner rim stay apart. A round corner is
  named after the two sides that it joins.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad

SIDES = ["F1:side0", "F1:side1", "F1:side2", "F1:side3"]
STRIP = "F3:offset_cap(F1:top)"
EXPECTED = {
    "outer rim, straight": SIDES,
    "outer rim, corners": [
        "F2:fillet(E{F1:side0|F1:side1})",
        "F2:fillet(E{F1:side0|F1:side3})",
        "F2:fillet(E{F1:side1|F1:side2})",
        "F2:fillet(E{F1:side2|F1:side3})",
    ],
    "edges of the inner rim": 8,
    "volume with a round outer rim": 11411.626,
}


def observe():
    upright = [f"E{{F1:side{a}|F1:side{b}}}" for a, b in ("01", "12", "23", "03")]
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 20).node))
        cad.send([_feature("F2", type="fillet", edges=upright, radius=5)])
        shell = {"type": "shell", "faces": ["F1:top"], "inside": 2, "outside": 0}
        cad.send([_feature("F3", **shell)])
        edges = [
            edge["name"] for edge in cad.query({"query": "edges", "body": "F1.b0"})
        ]
        rim = {
            edge[2:-1].replace(STRIP, "").strip("|"): edge
            for edge in edges
            if STRIP in edge
        }
        outer = {name: edge for name, edge in rim.items() if "offset" not in name}
        cad.send([_feature("F4", type="fillet", edges=[*outer.values()], radius=0.5)])
        return {
            "outer rim, straight": sorted(set(SIDES) & set(outer)),
            "outer rim, corners": sorted(set(outer) - set(SIDES)),
            "edges of the inner rim": len(rim) - len(outer),
            "volume with a round outer rim": round(cad.measure()[0].volume, 3),
        }


def _feature(uid, **definition):
    return Command("add_feature", {"uid": uid, "def": {"body": "F1.b0", **definition}})
