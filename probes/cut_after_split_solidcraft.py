"""Cut twice in SolidCraft, when the first cut splits the solid.

---
id: PROBE-CUT-01
question: Does a second cut still find every piece?
program: solidcraft
version: 0.75.0
conclusion: >-
  No. The name of the body stays with one piece, so a second cut misses the
  other piece without an error. One solid.combine with both tools is right.
---
"""

import math

import solidcraft

BAR = 40 * 10 * 10
HOLES = round(BAR - 2 * math.pi * 2**2 * 10, 6)
EXPECTED = {
    "two cuts": round(BAR - math.pi * 2**2 * 10, 6),
    "one cut with all tools": HOLES,
}


def observe():
    return {
        "two cuts": _volume([["Gap"], ["Left", "Right"]]),
        "one cut with all tools": _volume([["Gap", "Left", "Right"]]),
    }


def _volume(cuts):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _box(solid, "Bar", 60, 10, 10)
        _box(solid, "Gap", 20, 20, 20)
        for name, x in (("Left", -20), ("Right", 20)):
            solid.cylinder(
                diameter=4,
                height=20,
                base=[x, 0, -10],
                operation="new",
                body_name=name,
            )
        for tools in cuts:
            solid.combine(operation="cut", target="Bar", tools=tools, keep_tools=False)
        return round(design.measure()["total"]["volume_mm3"], 6)


def _box(solid, name, length, width, height):
    solid.box(
        length=length,
        width=width,
        height=height,
        corner=[-length / 2, -width / 2, -height / 2],
        operation="new",
        body_name=name,
    )
