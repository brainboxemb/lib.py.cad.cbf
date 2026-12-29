"""See which line of a sketch made a face, in SolidCraft.

---
id: PROBE-SKETCH-01
question: Does a face of an extrude or a revolve tell which line of the sketch made it?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. The name of the face holds the id that SolidCraft gave the line when it was
  drawn, for an extrude and for a revolve. The ends of an extrude are start and top.
---
"""

import solidcraft

OUTLINE = [[5, 0], [25, 0], [25, 8], [5, 20]]
LINES = ["F2:side:l1", "F2:side:l2", "F2:side:l3", "F2:side:l4"]
EXPECTED = {
    "ids of the lines": ["l1", "l2", "l3", "l4"],
    "faces of an extrude": [*LINES, "F2:start", "F2:top"],
    "faces of a revolve": LINES,
}


def observe():
    ids, extrude = _faces("extrude", distance=10)
    _, revolve = _faces("revolve", axis="Z")
    return {
        "ids of the lines": ids,
        "faces of an extrude": extrude,
        "faces of a revolve": revolve,
    }


def _faces(command, **options):
    with solidcraft.headless() as design:
        design.cmd.sketch.create(plane="XZ")
        lines = {"points": OUTLINE, "closed": True}
        drawn = design.call_command(id="sketch.line", params=lines)
        design.cmd.sketch.finish()
        made = getattr(design.cmd.solid, command)(**options)
        faces = design.body_topology(body=made["bodies"][0])["faces"]
        return drawn["created"]["curves"], sorted(face["name"] for face in faces)
