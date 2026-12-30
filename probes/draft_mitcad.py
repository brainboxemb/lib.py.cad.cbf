"""Tilt faces of a solid in MitCAD.

---
id: PROBE-DRAFT-02
question: How does MitCAD tilt faces, and what if a round edge is beside them?
program: mitcad
version: 0.98.0
conclusion: >-
  One feature does it. A positive angle takes material away on the side where the normal
  of the plane points to, and a negative one adds. A face keeps its name. Flat faces
  beside round corners are refused when the corners do not tilt along. A rounded rim
  above the sides is left out of the solid without an error. An angle of 0 or one
  without room is refused, and so is the top itself.
---
"""

import math

from cbf import Anchor, Axis, Box, Edges, this
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

BOX = Box(60, 40, 20, anchor=Anchor.BOTTOM)
SIDES = [f"F1:side{number}" for number in range(4)]
EXPECTED = {
    "four sides, 5 about the bottom": 44582.099,
    "four sides, -5 about the bottom": 51581.192,
    "four sides, 5 about the top, normal up": 51581.192,
    "four sides, 5 about the top, normal down": 44582.099,
    "one side": 47300.091,
    "flat sides beside round corners": "refused",
    "a rounded rim above the sides": 44582.099,
    "angle 0": "refused",
    "angle 60": "refused",
    "the top": "refused",
    "names after it": ["F1:bottom", *SIDES, "F1:top"],
}


def observe():
    upright = BOX.fillet(5, Edges.along(Axis.Z))
    rim = BOX.fillet(1, Edges.around(this.top))
    return {
        "four sides, 5 about the bottom": _draft(5),
        "four sides, -5 about the bottom": _draft(-5),
        "four sides, 5 about the top, normal up": _draft(5, height=20),
        "four sides, 5 about the top, normal down": _draft(5, height=20, up=-1),
        "one side": _draft(5, faces=SIDES[1:2]),
        "flat sides beside round corners": _draft(5, upright),
        "a rounded rim above the sides": _draft(5, rim),
        "angle 0": _draft(0),
        "angle 60": _draft(60),
        "the top": _draft(5, faces=["F1:top"]),
        "names after it": _draft(5, read=_names),
    }


def _volume(cad):
    return round(cad.measure()[0].volume, 3)


def _names(cad):
    faces = cad.design.query("faces", body="F1.b0")
    return sorted(face["names"][0] for face in faces)


def _draft(angle, solid=BOX, faces=SIDES, height=0, up=1, read=_volume):
    with MitCad() as cad:
        cad.send(cad.translate(solid.node))
        definition = {
            "type": "draft",
            "body": "F1.b0",
            "faces": faces,
            "plane": {"origin": [0, 0, height], "normal": [0, 0, up]},
            "angle": math.radians(angle),
            "tangent_chain": False,
        }
        try:
            cad.design.run(Command("add_feature", {"uid": "F9", "def": definition}))
        except BackendError:
            return "refused"
        return read(cad)
