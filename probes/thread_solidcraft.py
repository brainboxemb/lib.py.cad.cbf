"""Draw the groove of a thread in SolidCraft.

---
id: PROBE-THREAD-01
question: How large is a modeled thread, and where does it stop?
program: solidcraft
version: 0.76.0
conclusion: >-
  It drills the smallest diameter of the thread and cuts the groove in that. Above a
  bottom the groove stops 0.43 mm earlier for M6. A shorter thread, or one that goes
  through, is as long as we ask. An unknown size is refused.
---
"""

import solidcraft

EXPECTED = {
    "through": 229.572,
    "6 deep": 136.027,
    "6 deep, thread of 4": 129.813,
    "left-hand": 229.572,
    "M6.5": "refused",
}


def observe():
    return {
        "through": _removed(),
        "6 deep": _removed(depth=6),
        "6 deep, thread of 4": _removed(depth=6, thread_depth=4),
        "left-hand": _removed(hand="left"),
        "M6.5": _removed("M6.5"),
    }


def _removed(thread="M6", **options):
    """Return the volume that a hole takes out of a plate of 60 x 40 x 10."""
    with solidcraft.headless() as design:
        size = {"length": 60, "width": 40, "height": 10, "corner": [-30, -20, 0]}
        design.cmd.solid.box(**size, operation="new", body_name="Plate")
        place = {"position": [10, 0, 10], "thread": thread, "modeled": True}
        try:
            design.cmd.solid.hole(**place, **options)
        except solidcraft.SolidCraftError:
            return "refused"
        (body,) = design.measure()["bodies"]
        return round(24000 - body["volume_mm3"], 3)
