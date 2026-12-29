"""Ask SolidCraft which edges are smooth.

---
id: PROBE-SMOOTH-01
question: Can the program tell where two faces run on into each other?
program: solidcraft
version: 0.75.0
conclusion: >-
  Yes. It can select the edges where the faces meet at an angle, and tell what is
  selected. The two edges beside a round corner are not in it.
---
"""

import solidcraft

EXPECTED = {"edges": 15, "smooth": ["F2:side:a1|F2:side:l2", "F2:side:a1|F2:side:l3"]}


def observe():
    with solidcraft.headless() as design:
        design.cmd.sketch.create(plane="XY")
        corners = [[0, 0], [30, 0], [30, 20], [0, 20]]
        lines = {"points": corners, "closed": True}
        design.call_command(id="sketch.line", params=lines)
        corner = {"a": "l2", "b": "l3", "radius": 4}
        design.call_command(id="sketch.fillet", params=corner)
        design.cmd.sketch.finish()
        (body,) = design.cmd.solid.extrude(distance=10)["created_bodies"]
        asked = {"body": body, "angle_deg": 1}
        design.call_command(id="select.sharp_edges", params=asked)
        selected = design.call_command(id="selection.get", params={"detail": False})
        sharp = {item["index"] for item in selected["items"]}
        edges = design.body_topology(body=body)["edges"]
        smooth = [edge["name"] for edge in edges if edge["index"] not in sharp]
        return {"edges": len(edges), "smooth": sorted(smooth)}
