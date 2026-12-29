"""Place a rotated cylinder directly in SolidCraft.

---
id: PROBE-PLACE-01
question: Can one command create a cylinder in any direction and cut with it?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. solid.cylinder takes a base point and any direction as axis, and cuts
  at once. The result equals create, move twice and combine.
---
"""

import math

import solidcraft

PLATE = {"length": 60, "width": 40, "height": 10, "corner": [-30, -20, -5]}
TURN = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]
EXPECTED = {
    "separate steps": round(60 * 40 * 10 - math.pi * 4**2 * 20, 6),
    "one command": round(60 * 40 * 10 - math.pi * 4**2 * 20, 6),
    "tilted 30 degrees": round(
        60 * 40 * 10 - math.pi * 4**2 * 10 / math.cos(math.radians(30)), 6
    ),
}


def observe():
    tilt = [0, -math.sin(math.radians(30)), math.cos(math.radians(30))]
    start = [15, -20 * tilt[1], -20 * tilt[2]]
    return {
        "separate steps": _volume(_separate),
        "one command": _volume(_cut([15, 10, 0], [0, -1, 0], 20)),
        "tilted 30 degrees": _volume(_cut(start, tilt, 40)),
    }


def _separate(solid):
    solid.cylinder(
        diameter=8, height=20, base=[0, 0, -10], operation="new", body_name="Tool"
    )
    solid.move(bodies=["Tool"], matrix=TURN)
    solid.move(bodies=["Tool"], translate=[15, 0, 0])
    solid.combine(operation="cut", target="Plate", tools=["Tool"], keep_tools=False)


def _cut(base, axis, height):
    return lambda solid: solid.cylinder(
        diameter=8,
        height=height,
        base=base,
        axis=axis,
        operation="cut",
        targets=["Plate"],
    )


def _volume(cut):
    with solidcraft.headless() as design:
        design.cmd.solid.box(**PLATE, operation="new", body_name="Plate")
        cut(design.cmd.solid)
        return round(design.measure()["total"]["volume_mm3"], 6)
