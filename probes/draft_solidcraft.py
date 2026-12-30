"""Tilt faces of a solid in SolidCraft.

---
id: PROBE-DRAFT-01
question: How does SolidCraft tilt faces, and what if a round edge is beside them?
program: solidcraft
version: 0.77.0
conclusion: >-
  One command does it. A positive angle takes material away on the side where the normal
  of the plane points to, and a negative one adds. A face keeps its name. Flat faces may
  tilt without the round edges beside them, and a rounded rim follows. An angle of 0 or
  one without room is refused, and so is the top itself.
---
"""

import solidcraft

SIDES = ["F1:+x", "F1:-x", "F1:+y", "F1:-y"]
EXPECTED = {
    "four sides, 5 about the bottom": 44582.099,
    "four sides, -5 about the bottom": 51581.192,
    "four sides, 5 about the top, normal up": 51581.192,
    "four sides, 5 about the top, normal down": 44582.099,
    "one side": 47300.091,
    "flat sides beside round corners": 44157.219,
    "a rounded rim above the sides": 44549.887,
    "angle 0": "refused",
    "angle 60": "refused",
    "the top": "refused",
    "names after it": ["F1:+x", "F1:+y", "F1:+z", "F1:-x", "F1:-y", "F1:-z"],
}


def observe():
    return {
        "four sides, 5 about the bottom": _draft(5),
        "four sides, -5 about the bottom": _draft(-5),
        "four sides, 5 about the top, normal up": _draft(5, height=20),
        "four sides, 5 about the top, normal down": _draft(5, height=20, up=-1),
        "one side": _draft(5, faces=SIDES[:1]),
        "flat sides beside round corners": _draft(5, rounded=_is_upright),
        "a rounded rim above the sides": _draft(5, rounded=_is_rim, radius=1),
        "angle 0": _draft(0),
        "angle 60": _draft(60),
        "the top": _draft(5, faces=["F1:+z"]),
        "names after it": _draft(5, read=_names),
    }


def _is_upright(name):
    return "z" not in name


def _is_rim(name):
    return "F1:+z" in name


def _volume(design):
    return round(design.measure()["bodies"][0]["volume_mm3"], 3)


def _names(design):
    return sorted(face["name"] for face in design.body_topology(body="Block")["faces"])


def _draft(angle, faces=SIDES, height=0, up=1, rounded=None, radius=5, read=_volume):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        size = {"length": 60, "width": 40, "height": 20}
        solid.box(**size, corner=[-30, -20, 0], body_name="Block")
        if rounded:
            edges = design.body_topology(body="Block")["edges"]
            picks = [
                {"body": "Block", "index": edge["index"]}
                for edge in edges
                if rounded(edge["name"])
            ]
            solid.fillet(edges=picks, radius=radius)
        neutral = {"origin": [0, 0, height], "normal": [0, 0, up]}
        try:
            solid.draft(body="Block", faces=faces, angle=angle, neutral=neutral)
        except Exception:
            return "refused"
        return read(design)
