"""Mirror steps on the timeline of SolidCraft: a cut, a join, a hole and a combine.

---
id: PROBE-MIRROR-05
question: Which steps can a mirror repeat, and does the image follow a parameter?
program: solidcraft
version: 0.77.0
conclusion: >-
  All of them, also together with a chamfer, and a combine as well. After a change of
  the diameter the image has the new diameter too.
---
"""

import math

import solidcraft

PLATE = 200 * 40 * 10
HOLE = math.pi * 4**2 * 10
SMALL = math.pi * 3**2 * 10
RIM = math.pi * (61 / 3 - 16)

EXPECTED = {
    "cut, then another diameter": [
        round(PLATE - 2 * HOLE, 2),
        round(PLATE - 2 * SMALL, 2),
    ],
    "join": [round(PLATE + 2 * HOLE, 2)],
    "cut and chamfer": [round(PLATE - 2 * (HOLE + RIM), 2)],
    "hole": [round(PLATE - 2 * HOLE, 2)],
    "combine": [round(PLATE - 2 * HOLE, 2)],
}


def observe():
    return {
        "cut, then another diameter": _mirror(_cylinder("cut", 0), diameter="6"),
        "join": _mirror(_cylinder("join", 10)),
        "cut and chamfer": _mirror(_cut_and_chamfer),
        "hole": _mirror(_hole),
        "combine": _mirror(_combine),
    }


def _mirror(steps, diameter=None):
    """Make steps in a plate, mirror them, and measure; then change the diameter."""
    with solidcraft.headless() as design:
        design.cmd.parameters.add(name="size", expression="8")
        box = {"length": 200, "width": 40, "height": 10, "corner": [-100, -20, 0]}
        design.cmd.solid.box(**box, operation="new", body_name="Plate")
        names = steps(design)
        design.cmd.solid.mirror(features=names, plane="YZ", participants=["Plate"])
        found = [_volume(design)]
        if diameter:
            design.cmd.parameters.change(name="size", expression=diameter)
            found.append(_volume(design))
        return found


def _volume(design):
    return round(design.measure()["total"]["volume_mm3"], 2)


def _cylinder(operation, z):
    def steps(design):
        size = {"diameter": "size", "height": 10, "base": [-60, 0, z]}
        how = {"operation": operation, "targets": ["Plate"], "name": "Step"}
        design.cmd.solid.cylinder(**size, axis=[0, 0, 1], **how)
        return ["Step"]

    return steps


def _cut_and_chamfer(design):
    _cylinder("cut", 0)(design)
    design.cmd.solid.chamfer(edges=[[-56, 0, 10]], distance=1, name="Rim")
    return ["Step", "Rim"]


def _hole(design):
    place = {"position": [-60, 0, 10], "targets": ["Plate"]}
    design.cmd.solid.hole(**place, diameter=8, name="Step")
    return ["Step"]


def _combine(design):
    size = {"diameter": 8, "height": 30, "base": [-60, 0, -10], "axis": [0, 0, 1]}
    design.cmd.solid.cylinder(**size, operation="new", body_name="Tool")
    how = {"operation": "cut", "keep_tools": False, "name": "Step"}
    design.cmd.solid.combine(target="Plate", tools=["Tool"], **how)
    return ["Step"]
