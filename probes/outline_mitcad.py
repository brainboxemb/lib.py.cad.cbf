"""Draw an arc and round corners in a sketch, in MitCAD.

---
id: PROBE-OUTLINE-02
question: >-
  Can the program calculate an arc through a point and a round corner, and does a line
  keep its id?
program: mitcad
version: 0.86.0
conclusion: >-
  Yes. It chooses the ids of new curves itself, and tells them in its answer. A line
  keeps its id when its corner becomes round. Curves are joined when they use the same
  point, and a corner is chosen with that point.
---
"""

from cbf.backends import Command, MitCad

EXPECTED = {
    "arc": ["c3"],
    "line": ["c5"],
    "corner": ["c6"],
    "faces": ["F2:end", "F2:side(c3", "F2:side(c5", "F2:side(c6", "F2:start"],
}


def observe():
    points = [
        {"id": "p1", "type": "point", "at": [0, 0]},
        {"id": "p2", "type": "point", "at": [20, 0]},
    ]
    empty = {"constraints": [], "dimensions": []}
    sketch = {"type": "sketch", "plane": "xy", "entities": points, **empty}
    with MitCad() as cad:
        run = cad.design.run
        run(Command("add_feature", {"uid": "F1", "def": sketch}))
        arc = {"mode": "three_point", "start": "p1", "through": [10, 10], "end": "p2"}
        line = {"start": "p2", "end": "p1"}
        corner = {"points": ["p2"], "radius": 1}
        made = {
            "arc": run(Command("sketch.arc", {"sketch": "F1", **arc}))["made"],
            "line": run(Command("sketch.add_line", {"sketch": "F1", **line}))["made"],
            "corner": run(Command("sketch.fillet", {"sketch": "F1", **corner}))["made"],
        }
        (area,) = cad.design.query("profiles", sketch="F1")
        extrude = {
            "type": "extrude",
            "operation": "new_body",
            "profiles": [{"sketch": "F1", "region": area["region"]}],
            "extent": {"type": "distance", "distance": 1},
            "flip": False,
        }
        run(Command("add_feature", {"uid": "F2", "def": extrude}))
        names = [face["names"][0] for face in cad.design.query("faces", body="F2.b0")]
        short = [name.split("[")[0].split("(r{")[0] for name in names]
        return {**made, "faces": sorted(short)}
