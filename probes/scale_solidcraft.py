"""Scale a body in SolidCraft.

---
id: PROBE-SCALE-01
question: What does SolidCraft scale, along which axes, and does a face keep its name?
program: solidcraft
version: 0.77.0
conclusion: >-
  One command does it, about any point, with one factor or one for each axis. The axes
  are those of the world, so a box that was turned gets slanted. A face keeps its name.
  A factor of 0 or less is refused.
---
"""

import solidcraft

NAMES = ["F1:+x", "F1:+y", "F1:+z", "F1:-x", "F1:-y", "F1:-z"]
EXPECTED = {
    "factor 2 about the origin": (6400.0, [40.0, 80.0]),
    "factor 2 about its middle": (6400.0, [10.0, 50.0]),
    "a factor for each axis": (800.0, [40.0, 80.0]),
    "turned by 30 degrees, x 2": (1600.0, [-22.321, 22.321]),
    "factor 0": "refused",
    "factor -1": "refused",
    "names after it": NAMES,
}


def observe():
    return {
        "factor 2 about the origin": _scale(factor=2, origin=[0, 0, 0]),
        "factor 2 about its middle": _scale(factor=2, origin=[30, 0, 0]),
        "a factor for each axis": _scale(factors=[2, 0.5, 1], origin=[0, 0, 0]),
        "turned by 30 degrees, x 2": _scale(
            x=0, turn=30, factors=[2, 1, 1], origin=[0, 0, 0]
        ),
        "factor 0": _scale(factor=0, origin=[0, 0, 0]),
        "factor -1": _scale(factor=-1, origin=[0, 0, 0]),
        "names after it": _scale(factors=[2, 0.5, 1], origin=[0, 0, 0], read=_names),
    }


def _size(design):
    (body,) = design.measure()["bodies"]
    along_x = [round(body["bbox"][end][0], 3) for end in ("min", "max")]
    return round(body["volume_mm3"], 3), along_x


def _names(design):
    return sorted(face["name"] for face in design.body_topology(body="Block")["faces"])


def _scale(x=30, turn=0, read=_size, **how):
    """Scale a box of 20 x 10 x 4 with its middle at x."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        size = {"length": 20, "width": 10, "height": 4}
        solid.box(**size, corner=[x - 10, -5, -2], body_name="Block")
        if turn:
            solid.move(bodies=["Block"], axis=[0, 0, 1], angle=turn)
        try:
            solid.scale(bodies=["Block"], **how)
        except Exception:
            return "refused"
        return read(design)
