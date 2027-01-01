"""Take a cut back in SolidCraft, and use its shape as a body.

---
id: PROBE-CUT-03
question: Does a cut tell that it split a body, and is everything back without it?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes. The answer names the bodies that the cut made or removed. Without the cut
  the body is whole again under its own name.
---
"""

import solidcraft

EXPECTED = {
    "a cut that stays inside": {"made": 0, "removed": 0, "volume": 5800.0},
    "a cut in two": {"made": 1, "removed": 0, "volume": 4000.0},
    "a cut of everything": {"made": 0, "removed": 1, "volume": 0},
    "after the cut in two was deleted": {"bodies": ["Bar"], "volume": 6000.0},
}


def observe():
    return {
        "a cut that stays inside": _cut([20, 2, 5]),
        "a cut in two": _cut([20, 20, 20]),
        "a cut of everything": _cut([80, 20, 20]),
        "after the cut in two was deleted": _cut([20, 20, 20], is_deleted=True),
    }


def _cut(size, is_deleted=False):
    with solidcraft.headless() as design:
        _box(design, [60, 10, 10], operation="new", body_name="Bar")
        made = _box(design, size, operation="cut", targets=["Bar"])
        if is_deleted:
            design.cmd.timeline.delete(feature=made["feature"])
        found = design.measure()
        volume = round(found["total"]["volume_mm3"], 3)
        if is_deleted:
            return {
                "bodies": [one["name"] for one in found["bodies"]],
                "volume": volume,
            }
        made, removed = made["created_bodies"], made["removed_bodies"]
        return {"made": len(made), "removed": len(removed), "volume": volume}


def _box(design, size, **how):
    length, width, height = size
    corner = [-length / 2, -width / 2, -height / 2]
    sizes = {"length": length, "width": width, "height": height}
    return design.cmd.solid.box(**sizes, corner=corner, **how)
