"""Hollow a box with round corners in SolidCraft and round its outer rim.

---
id: PROBE-SHELL-01
question: Can the rim of a hollow box be chosen with the top and the sides of the box?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. The strip that is left at the open top keeps the name of the top. The faces
  inside get a name of their own, so the outer and the inner rim stay apart. A round
  corner is named after the two sides that it joins.
---
"""

import solidcraft

SIDES = {"F1:+x", "F1:-x", "F1:+y", "F1:-y"}
EXPECTED = {
    "outer rim, straight": ["F1:+x", "F1:+y", "F1:-x", "F1:-y"],
    "outer rim, corners": [
        "F2:blend(F1:+x|F1:+y)",
        "F2:blend(F1:+x|F1:-y)",
        "F2:blend(F1:+y|F1:-x)",
        "F2:blend(F1:-x|F1:-y)",
    ],
    "edges of the inner rim": 8,
    "volume with a round outer rim": 11411.626,
}


def observe():
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        corner = [-30, -20, 0]
        solid.box(length=60, width=40, height=20, corner=corner, body_name="Case")
        upright = [
            edge["index"]
            for edge in _edges(design)
            if set(edge["name"].split("|")) <= SIDES
        ]
        solid.fillet(edges=_picks(upright), radius=5)
        solid.shell(body="Case", faces=["F1:+z"], thickness=2)
        rim = {
            edge["name"].replace("F1:+z", "").strip("|"): edge["index"]
            for edge in _edges(design)
            if "F1:+z" in edge["name"].split("|")
        }
        outer = {name: index for name, index in rim.items() if "inner" not in name}
        solid.fillet(edges=_picks(outer.values()), radius=0.5, tangent_chain=False)
        return {
            "outer rim, straight": sorted(SIDES & set(outer)),
            "outer rim, corners": sorted(set(outer) - SIDES),
            "edges of the inner rim": len(rim) - len(outer),
            "volume with a round outer rim": round(
                design.measure()["bodies"][0]["volume_mm3"], 3
            ),
        }


def _edges(design):
    return design.body_topology(body="Case")["edges"]


def _picks(indices):
    return [{"body": "Case", "index": index} for index in indices]
