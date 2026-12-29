"""Draw an arc and a round corner in a sketch, in SolidCraft.

---
id: PROBE-OUTLINE-01
question: >-
  Can the program calculate an arc through a point and a round corner, and does a line
  keep its id?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. A curve can get an id of our own, and keeps it when its corner becomes round. A
  corner is chosen with the two curves beside it, so not when both meet at two corners.
---
"""

import solidcraft

EXPECTED = {
    "faces": ["F2:side:a1", "F2:side:arc", "F2:side:base", "F2:start", "F2:top"],
}


def observe():
    with solidcraft.headless() as design:
        design.cmd.sketch.create(plane="XY")
        points = {"start": [0, 0], "through": [10, 10], "end": [20, 0]}
        design.call_command(id="sketch.arc.three_point", params={**points, "id": "arc"})
        line = {"points": [[20, 0], [0, 0]], "ids": ["base"]}
        design.call_command(id="sketch.line", params=line)
        corner = {"a": "arc", "b": "base", "radius": 1}
        design.call_command(id="sketch.fillet", params=corner)
        design.cmd.sketch.finish()
        made = design.cmd.solid.extrude(distance=1)
        faces = design.body_topology(body=made["created_bodies"][0])["faces"]
        return {"faces": sorted(face["name"] for face in faces)}
